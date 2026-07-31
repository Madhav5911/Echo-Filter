from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-development-secret")
    DATABASE = str(BASE_DIR / "instance" / "echofilter.db")
    MODEL_PATH = str(BASE_DIR / "models" / "review_classifier.joblib")
    MODEL_METADATA_PATH = str(BASE_DIR / "models" / "evaluation_report.json")
    TRAINING_DATA = str(BASE_DIR / "data" / "training_reviews.csv")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
