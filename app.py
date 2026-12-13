from flask import Flask, redirect, url_for, session
from database.connection import get_database
from routes.auth import auth_bp
import os
from dotenv import load_dotenv

from flask_wtf.csrf import CSRFProtect

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")

csrf = CSRFProtect(app)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

# MongoDB connection
db = get_database()

# Create unique email index
db.users.create_index("email", unique=True)

# Register authentication routes
app.register_blueprint(auth_bp)

from routes.products import products_bp

app.register_blueprint(products_bp)

from routes.cart import cart_bp

app.register_blueprint(cart_bp)

from routes.orders import orders_bp

app.register_blueprint(orders_bp)

from routes.admin import admin_bp

app.register_blueprint(admin_bp)



@app.route("/")
def home():
    if "user_id" in session:
        if session.get("role") == "admin":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("customer_dashboard"))
    return redirect(url_for("auth.login"))


@app.route("/customer/dashboard")
def customer_dashboard():

    if session.get("role") != "customer":
        return redirect(url_for("auth.login"))

    from flask import render_template

    return render_template("customer_dashboard.html")





if __name__ == "__main__":
    if not app.secret_key:
        raise RuntimeError("SECRET_KEY is missing from .env")

    app.run(debug=True)