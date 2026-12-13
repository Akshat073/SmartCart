from flask import (
    Blueprint, render_template, redirect,
    url_for, session, request, flash
)
from database.connection import get_database
from bson import ObjectId
from datetime import datetime, timezone
import uuid

orders_bp = Blueprint("orders", __name__, url_prefix="/orders")

db = get_database()


# CHECKOUT PAGE
@orders_bp.route("/checkout")
def checkout():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    cart = db.carts.find_one({
        "user_id": session["user_id"]
    })

    if not cart or not cart.get("items"):
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart.view_cart"))

    items = cart["items"]

    subtotal = sum(
        float(item["unit_price"]) * int(item["quantity"])
        for item in items
    )

    user = db.users.find_one({
        "_id": ObjectId(session["user_id"])
    })

    return render_template(
        "checkout.html",
        items=items,
        subtotal=round(subtotal, 2),
        user=user
    )


# PLACE ORDER
@orders_bp.route("/place-order", methods=["POST"])
def place_order():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    # Get shipping details
    customer_name = request.form.get("customer_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    city = request.form.get("city", "").strip()
    state = request.form.get("state", "").strip()
    pincode = request.form.get("pincode", "").strip()

    # Validate required fields
    if not all([
        customer_name, email, phone,
        address, city, state, pincode
    ]):
        flash("Please fill in all shipping details.", "danger")
        return redirect(url_for("orders.checkout"))

    # Validate PIN code (Indian six-digit PIN)
    if not pincode.isdigit() or len(pincode) != 6:
        flash("Please enter a valid 6-digit PIN code.", "danger")
        return redirect(url_for("orders.checkout"))

    # Get customer's cart
    cart = db.carts.find_one({
        "user_id": session["user_id"]
    })

    if not cart or not cart.get("items"):
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart.view_cart"))

    items = cart["items"]

    # Calculate total using cart data
    total_amount = round(sum(
        float(item["unit_price"]) * int(item["quantity"])
        for item in items
    ), 2)

    # Create order document
    order = {
        "order_number": "SC-" + uuid.uuid4().hex[:10].upper(),
        "user_id": session["user_id"],
        "customer_name": customer_name,
        "email": email,
        "phone": phone,
        "shipping_address": {
            "address": address,
            "city": city,
            "state": state,
            "pincode": pincode
        },
        "items": items,
        "total_amount": total_amount,
        "payment_method": "Cash on Delivery",
        "payment_status": "Pending",
        "order_status": "Pending",
        "created_at": datetime.now(timezone.utc)
    }

    # Save order in MongoDB
    result = db.orders.insert_one(order)

    if result.inserted_id:

        # Clear cart only after successful order insertion
        db.carts.update_one(
            {"user_id": session["user_id"]},
            {"$set": {"items": []}}
        )

        session["last_order_number"] = order["order_number"]

        return redirect(url_for("orders.order_success"))

    flash("Unable to place your order. Please try again.", "danger")
    return redirect(url_for("orders.checkout"))


# ORDER SUCCESS PAGE
@orders_bp.route("/success")
def order_success():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    order_number = session.get("last_order_number")

    if not order_number:
        return redirect(url_for("customer_dashboard"))

    order = db.orders.find_one({
        "order_number": order_number,
        "user_id": session["user_id"]
    })

    if not order:
        return redirect(url_for("customer_dashboard"))

    return render_template(
        "order_success.html",
        order=order
    )


    # CUSTOMER ORDER HISTORY
@orders_bp.route("/my-orders")
def my_orders():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    orders = list(
        db.orders.find({
            "user_id": session["user_id"]
        }).sort("created_at", -1)
    )

    return render_template(
        "my_orders.html",
        orders=orders
    )