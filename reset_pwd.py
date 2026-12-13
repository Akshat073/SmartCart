from database.connection import get_database
from werkzeug.security import generate_password_hash
from getpass import getpass

db = get_database()

email = input("Enter your registered email: ").strip().lower()

user = db.users.find_one({"email": email})

if not user:
    print("User account not found.")
else:
    new_password = getpass("Enter new password: ")

    if len(new_password) < 8:
        print("Password must contain at least 8 characters.")
    else:
        confirm_password = getpass("Confirm new password: ")

        if new_password != confirm_password:
            print("Passwords do not match.")
        else:
            db.users.update_one(
                {"email": email},
                {"$set": {
                    "password_hash": generate_password_hash(new_password)
                }}
            )
            print("Password reset successfully!")