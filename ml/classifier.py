import csv
import json
import re
from collections import Counter
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline

MODEL_VERSION = "1.1.0"


def normalize_text(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def load_training_rows(path):
    with open(path, newline="", encoding="utf-8") as dataset:
        rows = list(csv.DictReader(dataset))
    usable = [row for row in rows if normalize_text(row.get("review_text"))]
    texts = [normalize_text(row["review_text"]) for row in usable]
    labels = [int(row["label"]) for row in usable]
    if len(texts) < 10 or len(set(labels)) != 2:
        raise ValueError("Training data needs at least 10 labelled reviews from both classes.")
    return texts, labels


def train_and_save(training_data, model_path, report_path):
    texts, labels = load_training_rows(training_data)
    x_train, x_test, y_train, y_test = train_test_split(texts, labels, test_size=0.25, random_state=42, stratify=labels)
    # Word n-grams capture phrases such as "five stars", while character
    # n-grams make the classifier less sensitive to capitalization, spelling,
    # and repeated punctuation commonly seen in deceptive reviews.
    def build_pipeline():
        return Pipeline([
            ("features", FeatureUnion([
                ("word", TfidfVectorizer(
                    lowercase=True, ngram_range=(1, 2), min_df=1,
                    sublinear_tf=True, strip_accents="unicode",
                )),
                ("character", TfidfVectorizer(
                    analyzer="char_wb", ngram_range=(3, 5), min_df=1,
                    sublinear_tf=True, strip_accents="unicode",
                )),
            ])),
            ("classifier", LogisticRegression(
                C=2.0, max_iter=2000, random_state=42, class_weight="balanced",
            )),
        ])

    evaluation_pipeline = build_pipeline()
    evaluation_pipeline.fit(x_train, y_train)
    predictions = evaluation_pipeline.predict(x_test)
    report = {
        "model_version": MODEL_VERSION,
        "algorithm": "Word TF-IDF (1-2 grams) + character TF-IDF (3-5 grams) + Logistic Regression",
        "training_rows": len(texts),
        "evaluation_training_rows": len(x_train),
        "test_rows": len(x_test),
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "classification_report": classification_report(y_test, predictions, output_dict=True, zero_division=0),
        "label_definition": {"0": "genuine", "1": "fake"},
    }
    model_path, report_path = Path(model_path), Path(report_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    # The holdout set is used only for the report.  Once evaluated, fit the
    # deployed model on every labelled example so it learns the maximum amount
    # of information available in the supplied training data.
    deployed_pipeline = build_pipeline()
    deployed_pipeline.fit(texts, labels)
    joblib.dump({"pipeline": deployed_pipeline, "version": MODEL_VERSION}, model_path)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def ensure_model(config):
    if not Path(config["MODEL_PATH"]).exists():
        train_and_save(config["TRAINING_DATA"], config["MODEL_PATH"], config["MODEL_METADATA_PATH"])
    return joblib.load(config["MODEL_PATH"])


def detect_signals(text):
    value = normalize_text(text)
    lower = value.lower()
    signals, tokens = [], re.findall(r"[a-zA-Z']+", lower)
    repetitions = [word for word, count in Counter(tokens).items() if len(word) > 3 and count >= 3]
    if repetitions:
        signals.append("Repeated wording detected")
    generic_terms = ("best product", "must buy", "highly recommend", "five stars", "life changing", "amazing product")
    if any(term in lower for term in generic_terms):
        signals.append("Generic promotional wording")
    punctuation_count = len(re.findall(r"[!?.]", value))
    letters = [char for char in value if char.isalpha()]
    upper_ratio = sum(char.isupper() for char in letters) / len(letters) if letters else 0
    if punctuation_count >= 5 or upper_ratio > 0.55:
        signals.append("Unusual punctuation or capitalization")
    if len(tokens) < 5:
        signals.append("Very short review text")
    return signals or ["No strong text-pattern signal detected"]


def predict_review(text, model_bundle):
    clean_text = normalize_text(text)
    if not clean_text:
        raise ValueError("Review text cannot be empty.")
    pipeline = model_bundle["pipeline"]
    fake_probability = float(pipeline.predict_proba([clean_text])[0][1])
    label = "Fake" if fake_probability >= 0.5 else "Genuine"
    confidence = fake_probability if label == "Fake" else 1 - fake_probability
    return {"label": label, "confidence": round(confidence * 100, 2), "signals": detect_signals(clean_text), "model_version": model_bundle.get("version", MODEL_VERSION)}
