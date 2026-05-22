import sqlite3

db_path = "database.db"  # make sure this points to your actual database

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Delete all users except the admin
cursor.execute("DELETE FROM users WHERE role != 'admin';")

conn.commit()

# Show remaining users
cursor.execute("SELECT id, name, email, role FROM users;")
for row in cursor.fetchall():
    print(row)

conn.close()

print("All non-admin users deleted. Only admin remains.")