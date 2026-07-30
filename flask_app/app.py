"""
Echo Filter - Flask Front-End API
----------------------------------
Lightweight Flask service that loads the trained model and exposes
a prediction endpoint used by the Streamlit UI. Also serves a simple
HTML landing page styled with static/style.css.

Run:
    python app.py
Runs on http://127.0.0.1:5000
"""

import os
import sys
import joblib
from flask import Flask, request, jsonify, render_template

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
from db_config import get_db_connection

MODEL_PATH = os.path.join(BASE_DIR, "ml", "model.pkl")

app = Flask(__name__, template_folder="templates", static_folder="../static")
model = joblib.load(MODEL_PATH)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "No review text provided"}), 400

    proba = model.predict_proba([text])[0][1]
    label = "FAKE" if proba >= 0.5 else "GENUINE"
    return jsonify({
        "label": label,
        "fake_probability": round(float(proba), 4),
    })


@app.route("/api/stats")
def stats():
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total FROM reviews")
            total = cur.fetchone()["total"]
            cur.execute("SELECT COUNT(*) AS fake FROM reviews WHERE predicted_label='CG'")
            fake = cur.fetchone()["fake"]
        conn.close()
        return jsonify({"total_reviews": total, "flagged_fake": fake})
    except Exception as e:
        return jsonify({"error": str(e)}), 500



if __name__ == "__main__":
    app.run(debug=True, port=5000)
