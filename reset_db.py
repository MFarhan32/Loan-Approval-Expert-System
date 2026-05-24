"""
reset_db.py — Full database reset script
-----------------------------------------
Deletes ALL users and ALL applications.
Creates a fresh admin account.

Run: python reset_db.py
"""

import sqlite3
from werkzeug.security import generate_password_hash

DB_PATH = "database.db"

ADMIN_NAME     = "Admin"
ADMIN_EMAIL    = "admin@gmail.com"
ADMIN_PASSWORD = "admin123"
ADMIN_ROLE     = "admin"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 1. Wipe all applications
cursor.execute("DELETE FROM applications;")
print(f"✅ Applications deleted: {cursor.rowcount} rows removed.")

# 2. Wipe all users
cursor.execute("DELETE FROM users;")
print(f"✅ Users deleted: {cursor.rowcount} rows removed.")

# 3. Reset auto-increment counters
cursor.execute("DELETE FROM sqlite_sequence WHERE name='applications';")
cursor.execute("DELETE FROM sqlite_sequence WHERE name='users';")
print("✅ ID counters reset to 0.")

# 4. Create fresh admin
hashed_password = generate_password_hash(ADMIN_PASSWORD)
cursor.execute(
    "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
    (ADMIN_NAME, ADMIN_EMAIL, hashed_password, ADMIN_ROLE),
)
print(f"✅ Admin created — Email: {ADMIN_EMAIL} | Password: {ADMIN_PASSWORD}")

conn.commit()
conn.close()

print()
print("=" * 45)
print("  Database reset complete!")
print(f"  Login: {ADMIN_EMAIL}")
print(f"  Password: {ADMIN_PASSWORD}")
print("=" * 45)
