"""
Echo Filter - Model Training
-----------------------------
Trains a TF-IDF + Logistic Regression classifier to detect fake
("CG") vs genuine ("OR") reviews, using data/reviews.csv (1000-1500
rows, produced by data/generate_dataset.py).

Also stores every review + prediction into a local SQLite database
(echofilter.db) so the app has a real SQL data store, as required.

Run:
    python train_model.py
"""

import os
import sys
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
from db_config import get_db_connection

DATA_PATH = os.path.join(BASE_DIR, "data", "reviews.csv")
MODEL_PATH = os.path.join(BASE_DIR, "ml", "model.pkl")


def load_data():
    df = pd.read_csv(DATA_PATH)
    df = df.dropna(subset=["text_", "label"])
    df["is_fake"] = (df["label"] == "CG").astype(int)
    return df


def build_sql_store():
    """Create/populate the MySQL data store for the project."""
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                review_id INT PRIMARY KEY,
                product VARCHAR(255),
                reviewer VARCHAR(100),
                rating INT,
                verified_purchase INT,
                review_text TEXT,
                true_label VARCHAR(10),
                predicted_label VARCHAR(10),
                fake_probability DOUBLE
            ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
        """)
    return conn


def train_and_store():
    df = load_data()
    X_train, X_test, y_train, y_test = train_test_split(
        df["text_"], df["is_fake"], test_size=0.2, random_state=42, stratify=df["is_fake"]
    )

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(stop_words="english", max_features=5000, ngram_range=(1, 2))),
        ("clf", LogisticRegression(max_iter=1000)),
    ])

    pipeline.fit(X_train, y_train)

    preds = pipeline.predict(X_test)
    print("Accuracy:", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds, target_names=["Genuine (OR)", "Fake (CG)"]))

    joblib.dump(pipeline, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")

    # Predict over the full dataset and persist to MySQL store
    all_preds = pipeline.predict(df["text_"])
    all_probs = pipeline.predict_proba(df["text_"])[:, 1]

    conn = build_sql_store()
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE reviews;")
        for i, row in df.iterrows():
            idx = df.index.get_loc(i)
            cur.execute("""
                REPLACE INTO reviews
                (review_id, product, reviewer, rating, verified_purchase,
                 review_text, true_label, predicted_label, fake_probability)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                int(row["review_id"]), row["product"], row["reviewer"],
                int(row["rating"]), int(row["verified_purchase"]), row["text_"],
                row["label"],
                "CG" if all_preds[idx] == 1 else "OR",
                float(all_probs[idx]),
            ))
    conn.close()
    print("MySQL data store populated successfully.")


if __name__ == "__main__":
    train_and_store()

