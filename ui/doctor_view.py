import streamlit as st
import pandas as pd
from src import db
from src.audit import log_action

def render():
    st.subheader("Doctor View (Anonymized Only)")

    try:
        patients = db.get_patients_anonymized_only()
    except Exception as e:
        st.error("Failed to load patients.")
        log_action("db_error", details=str(e))
        return

    if not patients:
        st.info("No patients yet.")
        return

    for p in patients:
        p["anonymized_name"] = p.get("anonymized_name") or "NOT_ANON"
        p["anonymized_contact"] = p.get("anonymized_contact") or "NOT_ANON"

    st.dataframe(pd.DataFrame(patients), use_container_width=True)
    log_action("doctor_view_anonymized")
