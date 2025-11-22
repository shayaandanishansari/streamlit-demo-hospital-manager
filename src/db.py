import sqlite3
from pathlib import Path
from typing import Optional, List, Dict, Any
import bcrypt
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "hospital.db"

def get_conn() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients(
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact TEXT NOT NULL,
            diagnosis TEXT NOT NULL,
            anonymized_name TEXT,
            anonymized_contact TEXT,
            date_added TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS logs(
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            role TEXT,
            action TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            details TEXT
        )
    """)

    conn.commit()
    seed_users_if_empty(conn)
    conn.close()

def seed_users_if_empty(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS c FROM users")
    c = cur.fetchone()["c"]
    if c > 0:
        return

    def hpw(p: str) -> str:
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(p.encode("utf-8"), salt).decode("utf-8")

    users = [
        ("admin", hpw("admin123"), "admin"),
        ("doctor", hpw("doc123"), "doctor"),
        ("receptionist", hpw("rec123"), "receptionist"),
    ]
    cur.executemany("INSERT INTO users(username, password, role) VALUES (?, ?, ?)", users)
    conn.commit()

# ---------- Users ----------
def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

# ---------- Patients ----------
def insert_patient(name: str, contact: str, diagnosis: str) -> int:
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    cur.execute("""
        INSERT INTO patients(name, contact, diagnosis, anonymized_name, anonymized_contact, date_added)
        VALUES(?, ?, ?, NULL, NULL, ?)
    """, (name, contact, diagnosis, now))
    pid = cur.lastrowid
    conn.commit()
    conn.close()
    return pid

def update_patient(patient_id: int, name: str, contact: str, diagnosis: str) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        UPDATE patients
        SET name = ?, contact = ?, diagnosis = ?
        WHERE patient_id = ?
    """, (name, contact, diagnosis, patient_id))
    conn.commit()
    conn.close()

def set_anonymized_fields(patient_id: int, anon_name: str, anon_contact: str) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        UPDATE patients
        SET anonymized_name = ?, anonymized_contact = ?
        WHERE patient_id = ?
    """, (anon_name, anon_contact, patient_id))
    conn.commit()
    conn.close()

def get_patients_raw() -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM patients ORDER BY patient_id DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def get_patients_anonymized_only() -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT patient_id, anonymized_name, anonymized_contact, diagnosis, date_added
        FROM patients
        ORDER BY patient_id DESC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def get_patients_for_receptionist() -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT patient_id,
               COALESCE(anonymized_name, 'NOT_ANON') AS anonymized_name,
               COALESCE(anonymized_contact, 'NOT_ANON') AS anonymized_contact,
               date_added
        FROM patients
        ORDER BY patient_id DESC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def get_patient_by_id(patient_id: int) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM patients WHERE patient_id = ?", (patient_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

# ---------- Logs ----------
def insert_log(user_id: Optional[int], role: Optional[str], action: str, details: str = "") -> None:
    conn = get_conn()
    cur = conn.cursor()
    ts = datetime.utcnow().isoformat()
    cur.execute("""
        INSERT INTO logs(user_id, role, action, timestamp, details)
        VALUES(?, ?, ?, ?, ?)
    """, (user_id, role, action, ts, details))
    conn.commit()
    conn.close()

def get_logs(limit: int = 500) -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT log_id, user_id, role, action, timestamp, details
        FROM logs
        ORDER BY log_id DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows
