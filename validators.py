"""Regular-expression checks for retail records."""
import re

CODE_PATTERN = r"^[A-Z]{2,5}-\d{3,6}$"
EMAIL_PATTERN = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
PHONE_PATTERN = r"^(?:\+91[- ]?)?[6-9]\d{9}$"


def check_code(code):
    code = code.strip().upper()
    if not re.fullmatch(CODE_PATTERN, code):
        raise ValueError("Product code must look like GROC-1001 (2–5 letters, hyphen, 3–6 digits).")
    return code


def check_email(email, required=True):
    email = email.strip().lower()
    if not email and not required:
        return None
    if not re.fullmatch(EMAIL_PATTERN, email):
        raise ValueError("Enter a valid email address.")
    return email


def check_phone(phone, required=True):
    phone = re.sub(r"[- ]", "", phone.strip())
    if not phone and not required:
        return None
    if not re.fullmatch(PHONE_PATTERN, phone):
        raise ValueError("Enter a valid Indian mobile number (10 digits, optional +91).")
    return phone


def check_name(name, label="Name"):
    name = " ".join(name.split())
    if len(name) < 2 or len(name) > 100:
        raise ValueError(f"{label} must have between 2 and 100 characters.")
    return name
