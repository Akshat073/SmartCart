from database.connection import get_database
from werkzeug.security import generate_password_hash
from datetime import datetime, timezone
from getpass import getpass

db = get_database()

print("========== SMARTCART ADMIN CREATION ==========")

name = input("Enter admin name: ").strip()
email = input("Enter admin email: ").strip().lower()
password = getpass("Enter admin password: ")

if not name or not email or not password:
    print("All fields are required.")
elif len(password) < 8:
    print("Password must contain at least 8 characters.")
elif db.users.find_one({"email": email}):
    print("An account with this email already exists.")
else:
    admin = {
        "name": name,
        "email": email,
        "password_hash": generate_password_hash(password),
        "role": "admin",
        "status": "Active",
        "created_at": datetime.now(timezone.utc)
    }

    db.users.insert_one(admin)
    print("Admin account created successfully!")