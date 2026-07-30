"""
Echo Filter - Support Page
-----------------------------
About, contact, and support information for the Echo Filter project.
"""

import os
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSS_PATH = os.path.join(BASE_DIR, "static", "style.css")

st.set_page_config(page_title="Echo Filter | Support", page_icon="💬", layout="centered")


def load_css():
    if os.path.exists(CSS_PATH):
        with open(CSS_PATH) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


load_css()

st.title("💬 Support & About")

st.markdown(
    """
    **Echo Filter** is a fake-review detection application that combines
    Machine Learning (TF-IDF + Logistic Regression), a SQL data store,
    a Django backend, and a Flask + Streamlit front end to help shoppers
    and sellers spot suspicious, AI-generated, or spam reviews before
    trusting them.

    If a review reads oddly generic, overly enthusiastic, or repetitive
    across many products, Echo Filter will flag it — helping keep
    marketplaces more trustworthy.
    """
)

st.divider()
st.subheader("Contact & Socials")

col1, col2 = st.columns(2)
with col1:
    st.markdown("**📸 Instagram**")
    st.markdown("[@sharma_g5911](https://instagram.com/sharma_g5911)")
with col2:
    st.markdown("**✉️ Email**")
    st.markdown("[madhav06060@gmail.com](mailto:madhav06060@gmail.com)")

st.write("")
st.info("Have feedback, found a bug, or want a feature added? Reach out via Instagram or email above.")
