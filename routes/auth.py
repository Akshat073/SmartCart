from flask import (
    Blueprint, render_template,
    request, redirect, url_for,
    flash, session
)

from database.connection import get_database

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from datetime import datetime, timezone
from pymongo.errors import DuplicateKeyError

from bson import ObjectId
from bson.errors import InvalidId

auth_bp = Blueprint("auth", __name__)

db = get_database()


# CUSTOMER REGISTRATION
@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for("auth.register"))

        if db.users.find_one({"email": email}):
            flash("Email already registered.", "danger")
            return redirect(url_for("auth.register"))

        user = {
            "name": name,
            "email": email,
            "password_hash": generate_password_hash(password),
            "role": "customer",
            "created_at": datetime.now(timezone.utc),
            "status": "Active"
        }

        try:
            result = db.users.insert_one(user)

            session.clear()
            session["user_id"] = str(result.inserted_id)
            session["role"] = "customer"
            session["name"] = name

            flash("Registration successful!", "success")

            return redirect(url_for("customer_dashboard"))

        except DuplicateKeyError:
            flash("Email already registered.", "danger")

    return render_template("register.html")


# USER LOGIN
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = db.users.find_one({"email": email})

        if user and user.get("status") == "Active" and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()

            session["user_id"] = str(user["_id"])
            session["role"] = user["role"]
            session["name"] = user["name"]

            flash("Login successful!", "success")

            if user["role"] == "admin":
                return redirect(url_for("admin.dashboard"))

            return redirect(url_for("customer_dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


# USER LOGOUT
@auth_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("auth.login"))



    # CUSTOMER PROFILE
@auth_bp.route("/profile", methods=["GET", "POST"])
def profile():

    if session.get("role") != "customer":
        return redirect(url_for("auth.login"))

    try:
        user_id = ObjectId(session["user_id"])
    except (InvalidId, KeyError):
        session.clear()
        return redirect(url_for("auth.login"))

    user = db.users.find_one({"_id": user_id})

    if not user:
        session.clear()
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        if not name:
            flash("Name cannot be empty.", "danger")
            return redirect(url_for("auth.profile"))

        db.users.update_one(
            {"_id": user_id},
            {"$set": {"name": name}}
        )

        session["name"] = name

        flash("Profile updated successfully!", "success")
        return redirect(url_for("auth.profile"))

    return render_template("profile.html", user=user)


# CHANGE PASSWORD
@auth_bp.route("/change-password", methods=["POST"])
def change_password():

    if session.get("role") != "customer":
        return redirect(url_for("auth.login"))

    try:
        user_id = ObjectId(session["user_id"])
    except (InvalidId, KeyError):
        session.clear()
        return redirect(url_for("auth.login"))

    user = db.users.find_one({"_id": user_id})

    if not user:
        session.clear()
        return redirect(url_for("auth.login"))

    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not check_password_hash(
        user["password_hash"], current_password
    ):
        flash("Current password is incorrect.", "danger")
        return redirect(url_for("auth.profile"))

    if len(new_password) < 8:
        flash("New password must contain at least 8 characters.", "danger")
        return redirect(url_for("auth.profile"))

    if new_password != confirm_password:
        flash("New passwords do not match.", "danger")
        return redirect(url_for("auth.profile"))

    db.users.update_one(
        {"_id": user_id},
        {"$set": {
            "password_hash": generate_password_hash(new_password)
        }}
    )

    flash("Password changed successfully!", "success")
    return redirect(url_for("auth.profile"))