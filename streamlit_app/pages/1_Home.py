"""
Echo Filter - Home Page
-------------------------
Main working page: paste a review, get a fake/genuine verdict from
the trained ML model, and see live stats pulled from the SQL store.
"""

import os
import sqlite3
import joblib
import streamlit as st
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH = os.path.join(BASE_DIR, "ml", "model.pkl")
import sys
sys.path.append(BASE_DIR)
from db_config import get_db_connection

st.set_page_config(page_title="Echo Filter | Home", page_icon="🏠", layout="centered")


def load_css():
    if os.path.exists(CSS_PATH):
        with open(CSS_PATH) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


load_css()


@st.cache_resource
def get_model():
    return joblib.load(MODEL_PATH)


def get_stats():
    try:
        conn = get_db_connection()
        df = pd.read_sql_query("SELECT * FROM reviews", conn)
        conn.close()
        return df
    except Exception:
        return None



st.title("🏠 Echo Filter — Home")
st.caption("Paste a product review below and Echo Filter will tell you whether it looks genuine or fake.")

model = get_model()

review_text = st.text_area("Review text", height=150, placeholder="e.g. Amazing product!!! Best purchase ever, buy it now!!!")

if st.button("Analyze Review", type="primary"):
    if not review_text.strip():
        st.warning("Please enter a review first.")
    else:
        proba = model.predict_proba([review_text])[0][1]
        is_fake = proba >= 0.5
        st.write("")
        if is_fake:
            st.markdown(f'<span class="badge-fake">⚠️ Likely FAKE ({proba*100:.1f}% confidence)</span>', unsafe_allow_html=True)
        else:
            st.markdown(f'<span class="badge-genuine">✅ Likely GENUINE ({(1-proba)*100:.1f}% confidence)</span>', unsafe_allow_html=True)
        st.progress(min(max(proba, 0.0), 1.0))

st.divider()
st.subheader("📊 Dataset Overview (SQL data store)")

df = get_stats()
if df is not None:
    total = len(df)
    fake_count = (df["predicted_label"] == "CG").sum()
    genuine_count = total - fake_count

    c1, c2, c3 = st.columns(3)
    c1.metric("Total reviews", total)
    c2.metric("Flagged fake", int(fake_count))
    c3.metric("Flagged genuine", int(genuine_count))

    with st.expander("Preview sample rows"):
        st.dataframe(df.sample(min(10, len(df)))[["product", "reviewer", "rating", "review_text", "true_label", "predicted_label"]])
else:
    st.warning("No SQL data store found yet. Run `python ml/train_model.py` first to build it.")
