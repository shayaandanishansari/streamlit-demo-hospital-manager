import streamlit as st
import pandas as pd
from src import db
from src.privacy import generate_anon_name, mask_contact
from src.audit import log_action

def render():
    st.subheader("Admin Dashboard")

    view_mode = st.radio("View mode", ["Raw data", "Anonymized data"], horizontal=True)

    try:
        patients_raw = db.get_patients_raw()
    except Exception as e:
        st.error("Failed to load patients.")
        log_action("db_error", details=str(e))
        return

    if view_mode == "Raw data":
        if patients_raw:
            st.dataframe(pd.DataFrame(patients_raw), use_container_width=True)
        else:
            st.info("No patients yet.")
        log_action("admin_view_raw")
    else:
        anon_rows = []
        for p in patients_raw:
            anon_rows.append({
                "patient_id": p["patient_id"],
                "anonymized_name": p.get("anonymized_name") or "NOT_ANON",
                "anonymized_contact": p.get("anonymized_contact") or "NOT_ANON",
                "diagnosis": p.get("diagnosis"),
                "date_added": p.get("date_added"),
            })
        if anon_rows:
            st.dataframe(pd.DataFrame(anon_rows), use_container_width=True)
        else:
            st.info("No patients yet.")
        log_action("admin_view_anonymized")

    st.divider()

    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        if st.button("Anonymize all records", type="primary"):
            if not patients_raw:
                st.warning("No patients to anonymize.")
            else:
                for p in patients_raw:
                    pid = p["patient_id"]
                    anon_name = generate_anon_name(pid)
                    anon_contact = mask_contact(p["contact"])
                    try:
                        db.set_anonymized_fields(pid, anon_name, anon_contact)
                    except Exception as e:
                        st.error(f"Failed to anonymize patient {pid}")
                        log_action("db_error", details=str(e))
                        return
                log_action("anonymize_all")
                st.success("All records anonymized.")
                st.rerun()

    with col2:
        if st.button("Refresh"):
            st.rerun()

    st.divider()
    st.subheader("Integrity Audit Log (Admin only)")
    try:
        logs = db.get_logs()
        if logs:
            st.dataframe(pd.DataFrame(logs), use_container_width=True)
        else:
            st.info("No logs yet.")
    except Exception as e:
        st.error("Failed to load logs.")
        log_action("db_error", details=str(e))
        logs = []

    st.divider()
    st.subheader("Backup / Export")

    if patients_raw:
        export_df = pd.DataFrame(patients_raw)
        csv = export_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Patients CSV",
            data=csv,
            file_name="patients_backup.csv",
            mime="text/csv",
            on_click=lambda: log_action("export_patients_csv"),
        )

    if logs:
        logs_df = pd.DataFrame(logs)
        csv_logs = logs_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Logs CSV",
            data=csv_logs,
            file_name="audit_logs.csv",
            mime="text/csv",
            on_click=lambda: log_action("export_logs_csv"),
        )
