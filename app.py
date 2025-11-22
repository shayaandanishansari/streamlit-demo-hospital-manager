import streamlit as st
from src.db import init_db
from src.auth import login_ui, logout
from ui.admin_view import render as admin_render
from ui.doctor_view import render as doctor_render
from ui.receptionist_view import render as receptionist_render
from ui.common import footer, header

st.set_page_config(page_title="Hospital Privacy Dashboard", layout="wide")

def main():
    init_db()

    header()

    if not st.session_state.get("logged_in"):
        login_ui()
        footer()
        return

    role = st.session_state.get("role")
    if role == "admin":
        admin_render()
    elif role == "doctor":
        doctor_render()
    elif role == "receptionist":
        receptionist_render()
    else:
        st.error("Unknown role. Please contact admin.")

    st.sidebar.divider()
    if st.sidebar.button("Logout"):
        logout()
        st.rerun()

    footer()

if __name__ == "__main__":
    main()
