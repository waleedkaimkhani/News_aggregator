import logging
import os
from contextlib import asynccontextmanager
from typing import List

import joblib
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from transformers import pipeline

from backend.config.settings import AppSettings
from backend.logging_config import setup_logging

settings = AppSettings()

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_models()
    logger.info("Model service startup complete.")
    yield


app = FastAPI(title="Model Inference Service", lifespan=lifespan)

embed_model = None
bias_clf = None
label_encoder = None
category_classifier = None

# TODO: Implement model loading from object storage (e.g., S3, GCS)
# or a model registry (e.g., MLflow)
# For now, models are expected to be available at the specified paths
# within the Docker image.


def load_models():
    global embed_model, bias_clf, label_encoder, category_classifier
    logger.info("Loading models...")
    try:
        # Load SentenceTransformer model
        embed_model_path = os.path.join(
            os.getcwd(), "models", settings.ml.embedding_model_name
        )
        embed_model = SentenceTransformer(embed_model_path)
        logger.info(f"Loaded embedding model from {embed_model_path}")

        # Load bias classifier and label encoder
        # Assuming these are saved as joblib files in the models directory
        # If not, this part will need adjustment based on how these models are handled.
        bias_clf_path = os.path.join(os.getcwd(), "models", "bias_clf.joblib")
        label_encoder_path = os.path.join(os.getcwd(), "models", "bias_le.joblib")

        if os.path.exists(bias_clf_path) and os.path.exists(label_encoder_path):
            bias_clf = joblib.load(bias_clf_path)
            label_encoder = joblib.load(label_encoder_path)
            logger.info(
                f"Loaded bias classifier from {bias_clf_path} and "
                f"label encoder from {label_encoder_path}"
            )
        else:
            logger.warning(
                f"Bias classifier or label encoder not found at {bias_clf_path} or "
                f"{label_encoder_path}. Skipping loading."
            )
            # Placeholder for now, if these are not loaded from files
            bias_clf = None
            label_encoder = None

        # Load category classifier
        category_model_path = os.path.join(
            os.getcwd(), "models", settings.ml.category_model_name
        )
        category_classifier = pipeline(
            "zero-shot-classification", model=category_model_path
        )
        logger.info(f"Loaded category classifier from {category_model_path}")

        logger.info("All models loaded successfully.")
    except Exception as e:
        logger.error(f"Error loading models: {e}", exc_info=True)
        raise


class TextToEmbed(BaseModel):
    texts: List[str]


class EmbeddingsToClassify(BaseModel):
    embeddings: List[List[float]]


class TextToCategorize(BaseModel):
    texts: List[str]
    categories: List[str]


@app.post("/embed")
async def embed_texts(data: TextToEmbed):
    if embed_model is None:
        raise HTTPException(status_code=500, detail="Embedding model not loaded")
    embeddings = embed_model.encode(data.texts, convert_to_numpy=True).tolist()
    return {"embeddings": embeddings}


@app.post("/bias_classify")
async def classify_bias(data: EmbeddingsToClassify):
    if bias_clf is None or label_encoder is None:
        raise HTTPException(status_code=500, detail="Bias classifier not loaded")
    X = np.array(data.embeddings).astype("float32")
    preds = bias_clf.predict_proba(X)
    classes = label_encoder.inverse_transform(range(len(label_encoder.classes_)))
    results = []
    for i in range(len(preds)):
        probs = {classes[j]: float(preds[i, j]) for j in range(len(classes))}
        normalized = {"left": 0.0, "center": 0.0, "right": 0.0}
        for k, v in probs.items():
            if k.lower() in ["left", "left-center", "leftcenter"]:
                normalized["left"] += v
            elif k.lower() in ["right", "right-center", "rightcenter"]:
                normalized["right"] += v
            else:
                normalized["center"] += v
        s = sum(normalized.values()) or 1.0
        for kk in normalized:
            normalized[kk] = normalized[kk] / s
        results.append(normalized)
    return {"bias_scores": results}


@app.post("/categorize")
async def categorize_texts(data: TextToCategorize):
    if category_classifier is None:
        raise HTTPException(status_code=500, detail="Categorization model not loaded")
    try:
        results = category_classifier(data.texts, data.categories)
        categories = [r["labels"][0] for r in results]
        return {"categories": categories}
    except Exception as e:
        logger.error(f"Error in categorize_texts: {e}", exc_info=True)
        return {"categories": ["Unknown"] * len(data.texts)}


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "models_loaded": embed_model is not None
        and bias_clf is not None
        and category_classifier is not None,
    }
