import streamlit as st
from src.db import insert_log

def log_action(action: str, details: str = "") -> None:
    user_id = st.session_state.get("user_id")
    role = st.session_state.get("role")
    try:
        insert_log(user_id=user_id, role=role, action=action, details=details)
    except Exception:
        pass
