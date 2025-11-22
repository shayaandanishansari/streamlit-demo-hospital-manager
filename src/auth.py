import streamlit as st
import bcrypt
from src.db import get_user_by_username
from src.audit import log_action

def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False

def login_ui():
    st.title("Login")
    st.write("Seeded accounts: admin/admin123, doctor/doc123, receptionist/rec123")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            user = get_user_by_username(username.strip())
            if user and verify_password(password, user["password"]):
                st.session_state.logged_in = True
                st.session_state.user_id = user["user_id"]
                st.session_state.username = user["username"]
                st.session_state.role = user["role"]
                log_action("login_success")
                st.success(f"Logged in as {user['role']}")
                st.rerun()
            else:
                log_action("login_fail", details=f"username={username}")
                st.error("Invalid username or password.")

def logout():
    log_action("logout")
    for k in ["logged_in", "user_id", "username", "role"]:
        if k in st.session_state:
            del st.session_state[k]
