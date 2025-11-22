# Privacy-Centric Hospital Dashboard (Assignment #4)

Streamlit + SQLite app demonstrating **Confidentiality, Integrity, and Availability (CIA)** with role-based access control and anonymization.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
streamlit run app.py
```

## Seeded Users

- **admin / admin123**
- **doctor / doc123**
- **receptionist / rec123**

## Demo Flow

1. Login as **receptionist** → add a patient → view masked/anonymized columns only.
2. Login as **admin** → view raw data → click **Anonymize all records**.
3. Login as **doctor** → see anonymized records only.
4. Login as **admin** → open Integrity Audit Log to show all tracked actions.
5. Export CSV backups for patients and logs.

## Notes

- Anonymized name format: `ANON_{1000 + patient_id}` (example: ANON_1021)
- Masked contact format: `XXX-XXX-4592`
- Errors are caught and logged for availability.

Good luck!
