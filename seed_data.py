"""Run: python seed_data.py  OR visit /admin/seed-demo as admin."""

import sqlite3

from ai.inference_engine import evaluate_loan
from database import connect_db, create_tables, save_application
from utils.auth import hash_password

DEMO_USERS = [
    ("Ali Khan", "ali@demo.com", "demo123", "user"),
    ("Sara Ahmed", "sara@demo.com", "demo123", "user"),
    ("Admin User", "admin@gmail.com", "admin123", "admin"),
]

DEMO_CNICS = ("35201-1234567-1", "61101-7654321-9")

DEMO_APPLICATIONS = [
    {
        "name": "Ali Khan",
        "phone": "03001234567",
        "cnic": "35201-1234567-1",
        "age": "28",
        "income": "120000",
        "expenses": "45000",
        "existing_debt": "20000",
        "credit_score": "720",
        "employment_type": "salaried",
        "job_years": "4",
        "tax_filer": "yes",
        "loan_amount": "1500000",
        "loan_purpose": "home",
        "loan_term": "120",
        "defaults": "0",
        "repaid_loans": "2",
        "dependents": "2",
        "collateral": "yes",
    },
    {
        "name": "Ali Khan",
        "phone": "03001234567",
        "cnic": "35201-1234567-1",
        "age": "22",
        "income": "35000",
        "expenses": "30000",
        "existing_debt": "50000",
        "credit_score": "520",
        "employment_type": "freelancer",
        "job_years": "0",
        "tax_filer": "no",
        "loan_amount": "800000",
        "loan_purpose": "personal",
        "loan_term": "36",
        "defaults": "1",
        "repaid_loans": "0",
        "dependents": "4",
        "collateral": "no",
    },
    {
        "name": "Sara Ahmed",
        "phone": "03009876543",
        "cnic": "61101-7654321-9",
        "age": "35",
        "income": "200000",
        "expenses": "60000",
        "existing_debt": "10000",
        "credit_score": "780",
        "employment_type": "government",
        "job_years": "8",
        "tax_filer": "yes",
        "loan_amount": "500000",
        "loan_purpose": "education",
        "loan_term": "24",
        "defaults": "0",
        "repaid_loans": "5",
        "dependents": "1",
        "collateral": "no",
    },
    {
        "name": "Sara Ahmed",
        "phone": "03009876543",
        "cnic": "61101-7654321-9",
        "age": "45",
        "income": "90000",
        "expenses": "55000",
        "existing_debt": "120000",
        "credit_score": "640",
        "employment_type": "business_owner",
        "job_years": "10",
        "tax_filer": "yes",
        "loan_amount": "2000000",
        "loan_purpose": "business",
        "loan_term": "60",
        "defaults": "0",
        "repaid_loans": "1",
        "dependents": "3",
        "collateral": "yes",
    },
    {
        "name": "Ali Khan",
        "phone": "03001234567",
        "cnic": "35201-1234567-1",
        "age": "19",
        "income": "25000",
        "expenses": "20000",
        "existing_debt": "0",
        "credit_score": "600",
        "employment_type": "unemployed",
        "job_years": "0",
        "tax_filer": "no",
        "loan_amount": "300000",
        "loan_purpose": "car",
        "loan_term": "12",
        "defaults": "0",
        "repaid_loans": "0",
        "dependents": "0",
        "collateral": "no",
    },
]


def _demo_already_seeded(cursor):
    placeholders = ",".join("?" * len(DEMO_CNICS))
    cursor.execute(
        f"SELECT COUNT(*) FROM applications WHERE cnic IN ({placeholders})",
        DEMO_CNICS,
    )
    return cursor.fetchone()[0] >= len(DEMO_APPLICATIONS)


def seed_demo_applications():
    """Insert demo users (skip existing) and sample applications (skip if already seeded)."""
    create_tables()
    conn = connect_db()
    cursor = conn.cursor()

    users_added = 0
    for name, email, password, role in DEMO_USERS:
        try:
            cursor.execute(
                "INSERT INTO users(name, email, password, role) VALUES (?, ?, ?, ?)",
                (name, email, hash_password(password), role),
            )
            users_added += 1
        except sqlite3.IntegrityError:
            pass

    apps_added = 0
    if _demo_already_seeded(cursor):
        conn.commit()
        conn.close()
        return {
            "users_added": users_added,
            "applications_added": 0,
            "skipped": True,
        }

    for form in DEMO_APPLICATIONS:
        result = evaluate_loan(form)
        save_application(cursor, form["name"], form, result)
        apps_added += 1

    conn.commit()
    conn.close()
    return {
        "users_added": users_added,
        "applications_added": apps_added,
        "skipped": False,
    }


if __name__ == "__main__":
    result = seed_demo_applications()
    if result["skipped"]:
        print("Demo users checked. Demo applications already exist — skipped duplicate seed.")
    else:
        print(
            f"Seeded {result['applications_added']} applications "
            f"({result['users_added']} new users)."
        )
