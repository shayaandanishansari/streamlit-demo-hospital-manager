import re
from cryptography.fernet import Fernet

def generate_anon_name(patient_id: int) -> str:
    # example: patient_id=21 -> ANON_1021
    return f"ANON_{1000 + int(patient_id)}"

def mask_contact(contact: str) -> str:
    digits = re.sub(r"\D", "", contact)
    last4 = digits[-4:].zfill(4)
    return f"XXX-XXX-{last4}"

# Bonus reversible encryption (optional)
_DEFAULT_KEY = Fernet.generate_key()
_fernet = Fernet(_DEFAULT_KEY)

def encrypt_field(value: str) -> str:
    return _fernet.encrypt(value.encode("utf-8")).decode("utf-8")

def decrypt_field(token: str) -> str:
    return _fernet.decrypt(token.encode("utf-8")).decode("utf-8")
