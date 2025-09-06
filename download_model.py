
import os
from transformers import AutoTokenizer, AutoModelForSequenceClassification

def download_model():
    model_name = "facebook/bart-large-mnli"
    model_dir = os.path.join("backend", "models", model_name)

    if not os.path.exists(model_dir):
        os.makedirs(model_dir)

    print(f"Downloading model {model_name} to {model_dir}...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)

    tokenizer.save_pretrained(model_dir)
    model.save_pretrained(model_dir)
    print("Model downloaded successfully.")

if __name__ == "__main__":
    download_model()
