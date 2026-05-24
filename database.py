import json
import sqlite3
from datetime import datetime


APPLICATION_COLUMNS = [
    ("phone", "TEXT"),
    ("cnic", "TEXT"),
    ("expenses", "INTEGER"),
    ("existing_debt", "INTEGER"),
    ("job_years", "REAL"),
    ("tax_filer", "TEXT"),
    ("loan_purpose", "TEXT"),
    ("loan_term", "INTEGER"),
    ("defaults", "INTEGER"),
    ("repaid_loans", "INTEGER"),
    ("dependents", "INTEGER"),
    ("late_payments", "INTEGER"),
    ("bankruptcies", "INTEGER"),
    ("collateral", "TEXT"),
    ("confidence", "REAL"),
    ("risk_level", "TEXT"),
    ("interest_rate", "REAL"),
    ("emi", "REAL"),
    ("recommended_amount", "INTEGER"),
    ("summary", "TEXT"),
    ("fired_rules", "TEXT"),
    ("reasons", "TEXT"),
    ("rule_trace", "TEXT"),
    ("backward_analysis", "TEXT"),
    ("explanation", "TEXT"),
    ("inference_method", "TEXT"),
    ("created_at", "TEXT"),
]


def connect_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


def _add_column_if_missing(cursor, table, column, col_type):
    cursor.execute(f"PRAGMA table_info({table})")
    existing = {row[1] for row in cursor.fetchall()}
    if column not in existing:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")


def migrate_applications_table(cursor):
    for column, col_type in APPLICATION_COLUMNS:
        _add_column_if_missing(cursor, "applications", column, col_type)


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            role TEXT DEFAULT 'user'
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS applications(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT,
            age INTEGER,
            credit_score INTEGER,
            income INTEGER,
            loan_amount INTEGER,
            employment_type TEXT,
            decision TEXT,
            certainty_factor REAL
        )
        """
    )

    migrate_applications_table(cursor)
    conn.commit()
    conn.close()


def save_application(cursor, user_name, form_data, result):
    fired_rules     = json.dumps(result.get("fired_rules", []))
    reasons         = json.dumps(result.get("reasons", []))
    rule_trace      = json.dumps(result.get("rule_trace", []))
    backward        = json.dumps(result.get("backward_analysis", {}))
    explanation     = result.get("explanation", "")
    inference_method = result.get("inference_method", "Forward Chaining + CF")

    cursor.execute(
        """
        INSERT INTO applications(
            user_name, age, credit_score, income, loan_amount, employment_type,
            decision, certainty_factor, phone, cnic, expenses, existing_debt,
            job_years, tax_filer, loan_purpose, loan_term, defaults, repaid_loans,
            dependents, late_payments, bankruptcies, collateral,
            confidence, risk_level, interest_rate, emi,
            recommended_amount, summary, fired_rules, reasons, rule_trace,
            backward_analysis, explanation, inference_method, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_name,
            int(form_data.get("age", 0)),
            int(form_data.get("credit_score", 0)),
            int(form_data.get("income", 0)),
            int(form_data.get("loan_amount", 0)),
            form_data.get("employment_type", ""),
            result["decision"],
            result["certainty_factor"],
            form_data.get("phone", ""),
            form_data.get("cnic", ""),
            int(form_data.get("expenses", 0)),
            int(form_data.get("existing_debt", 0)),
            float(form_data.get("job_years", 0)),
            form_data.get("tax_filer", "no"),
            form_data.get("loan_purpose", ""),
            int(form_data.get("loan_term", 60)),
            int(form_data.get("defaults", 0)),
            int(form_data.get("repaid_loans", 0)),
            int(form_data.get("dependents", 0)),
            int(form_data.get("late_payments", 0)),
            int(form_data.get("bankruptcies", 0)),
            form_data.get("collateral", "no"),
            result["confidence"],
            result["risk_level"],
            result["interest_rate"],
            result["emi"],
            int(result["recommended_amount"]),
            result["summary"],
            fired_rules,
            reasons,
            rule_trace,
            backward,
            explanation,
            inference_method,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    return cursor.lastrowid


def parse_application_row(row):
    app = dict(row)
    for key in ("fired_rules", "reasons", "rule_trace"):
        if app.get(key):
            try:
                app[key] = json.loads(app[key])
            except (json.JSONDecodeError, TypeError):
                app[key] = []
        else:
            app[key] = []
    for key in ("backward_analysis",):
        if app.get(key):
            try:
                app[key] = json.loads(app[key])
            except (json.JSONDecodeError, TypeError):
                app[key] = {}
        else:
            app[key] = {}
    return app
