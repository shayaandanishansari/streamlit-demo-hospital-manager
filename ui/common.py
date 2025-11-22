import streamlit as st
from datetime import datetime

def header():
    st.markdown(
        """
        <style>
        .big-title { font-size: 28px; font-weight: 700; margin-bottom: 6px; }
        .subtle { color: #888; font-size: 14px; margin-bottom: 18px;}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="big-title">🏥 Privacy-Centric Hospital Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtle">Confidentiality • Integrity • Availability (CIA)</div>', unsafe_allow_html=True)

def footer():
    st.sidebar.markdown("---")
    st.sidebar.caption(f"Last sync: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}")
