"""
Echo Filter - Streamlit Front-End (with User Authentication)
-------------------------------------------------------------
Interactive landing page featuring User Login, Registration,
Session State management, and multi-page application routing.

Run from project root:
    streamlit run streamlit_app/app.py
"""

import os
import sys
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
import auth

st.set_page_config(page_title="Echo Filter | Login & Welcome", page_icon="🕵️", layout="centered")

CSS_PATH = os.path.join(BASE_DIR, "static", "style.css")


def load_css():
    if os.path.exists(CSS_PATH):
        with open(CSS_PATH) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


load_css()

# Initialize session state for user login
if "user" not in st.session_state:
    st.session_state["user"] = None

# Sidebar User Status
with st.sidebar:
    st.markdown("### 🕵️ Echo Filter")
    if st.session_state["user"]:
        user = st.session_state["user"]
        st.markdown(f'<div class="user-badge">👤 {user["username"]} ({user["role"].upper()})</div>', unsafe_allow_html=True)
        st.caption(f"Email: {user['email']}")
        st.write("")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state["user"] = None
            st.rerun()
    else:
        st.warning("🔒 Not logged in")
        st.caption("Log in below to access all detection features.")

st.markdown(
    """
    <div style="text-align:center; padding-top:20px;">
        <h1 style="font-size:2.8rem;">🕵️ Echo Filter</h1>
        <p style="font-size:1.1rem; color:#94a3b8;">
            AI-Powered Fake Product Review Detection System
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")

# Render Login UI if not authenticated
if not st.session_state["user"]:
    st.info("💡 Default Admin Credentials: Username: `admin` | Password: `admin123`")
    
    tab_login, tab_register = st.tabs(["🔐 Sign In", "📝 Create Account"])
    
    with tab_login:
        st.subheader("Login to your account")
        login_user = st.text_input("Username or Email", key="login_user_input")
        login_pwd = st.text_input("Password", type="password", key="login_pwd_input")
        
        if st.button("Login", type="primary", use_container_width=True):
            success, res = auth.authenticate_user(login_user, login_pwd)
            if success:
                st.session_state["user"] = res
                st.success(f"Welcome back, **{res['username']}**!")
                st.rerun()
            else:
                st.error(res)

    with tab_register:
        st.subheader("Create a new account")
        reg_user = st.text_input("Username", key="reg_user_input")
        reg_email = st.text_input("Email", key="reg_email_input")
        reg_pwd = st.text_input("Password (min 6 chars)", type="password", key="reg_pwd_input")
        reg_pwd_confirm = st.text_input("Confirm Password", type="password", key="reg_pwd_confirm")
        
        if st.button("Register Account", use_container_width=True):
            if reg_pwd != reg_pwd_confirm:
                st.error("Passwords do not match.")
            else:
                success, msg = auth.register_user(reg_user, reg_email, reg_pwd)
                if success:
                    st.success(msg)
                else:
                    st.error(msg)
else:
    user = st.session_state["user"]
    st.success(f"🎉 **Authentication Active**: Logged in as **{user['username']}** ({user['email']})")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 🔍 Detector Tool")
        st.markdown(
            "Go to the **1_Home** page from the left sidebar to paste product reviews and get instant AI verdicts."
        )
    with col2:
        st.markdown("### 📊 Database Insights")
        st.markdown(
            "Access real-time MySQL dataset metrics, count of flagged fake reviews, and preview raw data records."
        )

st.write("")
st.markdown(
    """
    <div class="footer-social" style="text-align:center; margin-top:40px; color:#94a3b8;">
        Built by <b>Madhav</b> &nbsp;|&nbsp;
        Instagram: <a href="https://instagram.com/sharma_g5911" target="_blank">@sharma_g5911</a>
        &nbsp;|&nbsp; Email: madhav06060@gmail.com
    </div>
    """,
    unsafe_allow_html=True,
)
