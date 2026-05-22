from functools import wraps

from flask import redirect, session
from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(password):
    return generate_password_hash(password)


def verify_password(stored_password, provided_password):
    if stored_password.startswith("pbkdf2:") or stored_password.startswith("scrypt:"):
        return check_password_hash(stored_password, provided_password)
    return stored_password == provided_password


def needs_rehash(stored_password):
    return not (
        stored_password.startswith("pbkdf2:")
        or stored_password.startswith("scrypt:")
    )


def login_required(role=None):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if "user_name" not in session:
                return redirect("/")
            if role and session.get("role") != role:
                if session.get("role") == "admin":
                    return redirect("/admin-dashboard")
                return redirect("/dashboard")
            return view_func(*args, **kwargs)

        return wrapped

    return decorator
