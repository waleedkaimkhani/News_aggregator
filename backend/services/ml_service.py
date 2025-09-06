import logging

import numpy as np
import requests
from sqlalchemy.orm import Session

from backend.config.settings import AppSettings
from backend.database import Article, get_db

logger = logging.getLogger(__name__)


def compute_embeddings_and_bias(
    db: Session, article_ids: list[str], settings: AppSettings
):
    logger.info("Computing embeddings and bias scores...")
    try:
        articles = db.query(Article).filter(Article.id.in_(article_ids)).all()
        if not articles:
            logger.info("No articles to compute embeddings and bias for.")
            return

        texts = [(a.title + "\n" + (a.snippet or "")) for a in articles]

        # Call model service for embeddings
        embed_response = requests.post(
            f"{settings.ml.MODEL_SERVICE_URL}/embed", json={"texts": texts}
        )
        embed_response.raise_for_status()
        embeddings = np.array(embed_response.json()["embeddings"])

        # Call model service for bias classification
        bias_response = requests.post(
            f"{settings.ml.MODEL_SERVICE_URL}/bias_classify",
            json={"embeddings": embeddings.tolist()},
        )
        bias_response.raise_for_status()
        bias_scores = bias_response.json()["bias_scores"]

        for i, article in enumerate(articles):
            article.bias_score = bias_scores[i]
            article.embedding = (
                embeddings[i].astype("float32").tolist()
            )  # Store embedding as list of floats

            db.add(article)

        db.commit()
        logger.info(
            f"Computed embeddings and bias scores for {len(articles)} articles."
        )

    except Exception as e:
        db.rollback()
        logger.error(f"Error computing embeddings and bias scores: {e}", exc_info=True)


def _call_categorize_service(texts: list[str], settings: AppSettings) -> list[str]:
    categories = [
        "Politics",
        "Business",
        "Technology",
        "Sports",
        "Entertainment",
        "World",
        "Health",
        "Science",
        "Education",
        "Environment",
        "Crime",
        "Opinion",
        "Travel",
        "Lifestyle",
        "Culture",
        "Food",
        "Finance",
    ]

    logger.info(f"Sending {len(texts)} articles to be categorized in batches.")

    batch_size = settings.ml.CATEGORIZE_BATCH_SIZE
    batch_timeout = settings.ml.CATEGORIZE_TIMEOUT
    categorized_results = []

    for start in range(0, len(texts), batch_size):
        end = start + batch_size
        batch_texts = texts[start:end]
        logger.info(
            f"Categorizing batch {start}:{min(end, len(texts))} "
            f"(size={len(batch_texts)})"
        )
        try:
            resp = requests.post(
                f"{settings.ml.MODEL_SERVICE_URL}/categorize",
                json={"texts": batch_texts, "categories": categories},
                timeout=batch_timeout,
            )
            logger.info(
                f"Received response from model service for batch starting at {start} "
                f"with status code: {resp.status_code}"
            )
            resp.raise_for_status()
            batch_cats = resp.json().get("categories", [])

            if len(batch_cats) != len(batch_texts):
                logger.warning(
                    (
                        "Batch categorize length mismatch (got %s for %s); "
                        "padding with 'Unknown'."
                    ),
                    len(batch_cats),
                    len(batch_texts),
                )
                if len(batch_cats) < len(batch_texts):
                    batch_cats += ["Unknown"] * (len(batch_texts) - len(batch_cats))
                else:
                    batch_cats = batch_cats[: len(batch_texts)]

        except Exception as exc:
            logger.error(
                (
                    "Error calling model service categorize endpoint for "
                    "batch starting at %s: %s"
                ),
                start,
                exc,
                exc_info=True,
            )
            batch_cats = ["Unknown"] * len(batch_texts)

        categorized_results.extend(batch_cats)

    return categorized_results


def categorize_articles(article_ids: list[str], settings: AppSettings):
    logger.info(f"Categorizing {len(article_ids)} articles...")

    db = get_db()
    try:
        articles = db.query(Article).filter(Article.id.in_(article_ids)).all()
        if not articles:
            logger.info("No articles to categorize.")
            return
        texts = [(a.title + "\n" + (a.snippet or "")) for a in articles]
    finally:
        db.close()

    try:
        categorized_results = _call_categorize_service(texts, settings)

        db = get_db()
        try:
            for i, article_id in enumerate(article_ids):
                category = (
                    categorized_results[i]
                    if i < len(categorized_results)
                    else "Unknown"
                )
                db.query(Article).filter(Article.id == article_id).update(
                    {"category": category}
                )

            db.commit()
            logger.info(f"Successfully categorized {len(article_ids)} articles.")
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating articles with categories: {e}", exc_info=True)
        finally:
            db.close()

    except Exception as e:
        logger.error(f"Error categorizing articles: {e}", exc_info=True)
