import streamlit as st
import pandas as pd
from src import db
from src.audit import log_action

def render():
    st.subheader("Receptionist View (Create/Edit without seeing sensitive data)")

    tabs = st.tabs(["Add Patient", "Edit Patient", "View Patients"])

    with tabs[0]:
        with st.form("add_patient_form"):
            name = st.text_input("Patient Name")
            contact = st.text_input("Contact Number")
            diagnosis = st.text_area("Diagnosis / Notes")
            submitted = st.form_submit_button("Add Patient", type="primary")
            if submitted:
                if not name or not contact or not diagnosis:
                    st.warning("Please fill all fields.")
                else:
                    try:
                        pid = db.insert_patient(name, contact, diagnosis)
                        log_action("create_patient", details=f"patient_id={pid}")
                        st.success(f"Patient added (ID {pid}). Admin should anonymize later.")
                    except Exception as e:
                        st.error("Failed to add patient.")
                        log_action("db_error", details=str(e))

    with tabs[1]:
        st.caption("Pick a patient by ID. Existing sensitive values are not shown.")
        try:
            patients_list = db.get_patients_for_receptionist()
        except Exception as e:
            st.error("Failed to load patients.")
            log_action("db_error", details=str(e))
            patients_list = []

        if not patients_list:
            st.info("No patients to edit.")
        else:
            ids = [p["patient_id"] for p in patients_list]
            selected_id = st.selectbox("Patient ID", ids)

            with st.form("edit_patient_form"):
                new_name = st.text_input("New Patient Name (enter full value)")
                new_contact = st.text_input("New Contact (enter full value)")
                new_diagnosis = st.text_area("New Diagnosis / Notes (enter full value)")
                upd = st.form_submit_button("Update Patient")
                if upd:
                    if not new_name or not new_contact or not new_diagnosis:
                        st.warning("Please fill all fields for update.")
                    else:
                        try:
                            db.update_patient(selected_id, new_name, new_contact, new_diagnosis)
                            log_action("update_patient", details=f"patient_id={selected_id}")
                            st.success("Patient updated.")
                        except Exception as e:
                            st.error("Failed to update patient.")
                            log_action("db_error", details=str(e))

    with tabs[2]:
        try:
            patients = db.get_patients_for_receptionist()
        except Exception as e:
            st.error("Failed to load patients.")
            log_action("db_error", details=str(e))
            return

        if not patients:
            st.info("No patients yet.")
        else:
            st.dataframe(pd.DataFrame(patients), use_container_width=True)
            log_action("receptionist_view_patients")
