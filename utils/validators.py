import re


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
CNIC_RE = re.compile(r"^\d{5}-\d{7}-\d$")
PHONE_RE = re.compile(r"^03\d{9}$")


def validate_signup(name, email, password):
    errors = []
    if not name or len(name.strip()) < 2:
        errors.append("Name must be at least 2 characters.")
    if not email or not EMAIL_RE.match(email):
        errors.append("Enter a valid email address.")
    if not password or len(password) < 6:
        errors.append("Password must be at least 6 characters.")
    return errors


def validate_application_form(data):
    errors = []
    try:
        age = int(data.get("age", 0))
        if age < 18 or age > 100:
            errors.append("Age must be between 18 and 100.")
    except (TypeError, ValueError):
        errors.append("Invalid age.")

    phone = (data.get("phone") or "").strip()
    if not PHONE_RE.match(phone):
        errors.append("Phone must be 11 digits starting with 03.")

    cnic = (data.get("cnic") or "").strip()
    if not CNIC_RE.match(cnic):
        errors.append("CNIC format must be XXXXX-XXXXXXX-X.")

    try:
        credit = int(data.get("credit_score", 0))
        if credit < 300 or credit > 850:
            errors.append("Credit score must be between 300 and 850.")
    except (TypeError, ValueError):
        errors.append("Invalid credit score.")

    for field in ("income", "expenses", "existing_debt", "loan_amount"):
        try:
            if int(data.get(field, -1)) < 0:
                errors.append(f"{field.replace('_', ' ').title()} cannot be negative.")
        except (TypeError, ValueError):
            errors.append(f"Invalid {field.replace('_', ' ')}.")

    return errors
