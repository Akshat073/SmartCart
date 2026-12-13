
from flask import Blueprint, render_template, redirect, url_for, session, flash, request
from database.connection import get_database

cart_bp = Blueprint("cart", __name__, url_prefix="/cart")


def get_cart_collection():
    db = get_database()
    return db.carts


@cart_bp.route("/")
def view_cart():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    cart = get_cart_collection().find_one({
        "user_id": session["user_id"]
    })

    items = cart.get("items", []) if cart else []

    subtotal = sum(
        float(item["unit_price"]) * int(item["quantity"])
        for item in items
    )

    return render_template(
        "cart.html",
        items=items,
        subtotal=round(subtotal, 2)
    )


@cart_bp.route("/add/<product_id>", methods=["POST"])
def add_to_cart(product_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_database()

    product = db.products.find_one({"_id": product_id})

    if not product:
        flash("Product not found.", "danger")
        return redirect(url_for("products.shop"))

    cart_collection = get_cart_collection()

    cart_collection.update_one(
        {"user_id": session["user_id"]},
        {
            "$setOnInsert": {
                "user_id": session["user_id"]
            },
            "$push": {
                "items": {
                    "product_id": product["_id"],
                    "name": product["name"],
                    "brand": product.get("brand", ""),
                    "unit_price": float(product["unit_price_usd"]),
                    "quantity": 1
                }
            }
        },
        upsert=True
    )

    flash("Product added to cart!", "success")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/remove/<product_id>", methods=["POST"])
def remove_from_cart(product_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    get_cart_collection().update_one(
        {"user_id": session["user_id"]},
        {
            "$pull": {
                "items": {"product_id": product_id}
            }
        }
    )

    flash("Product removed from cart.", "success")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/update/<product_id>/<action>", methods=["POST"])
def update_quantity(product_id, action):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if action not in ("increase", "decrease"):
        flash("Invalid quantity action.", "danger")
        return redirect(url_for("cart.view_cart"))

    cart = get_cart_collection().find_one({
        "user_id": session["user_id"],
        "items.product_id": product_id
    })

    if not cart:
        flash("Product not found in cart.", "danger")
        return redirect(url_for("cart.view_cart"))

    item = next(
        (i for i in cart["items"] if i["product_id"] == product_id),
        None
    )

    if not item:
        return redirect(url_for("cart.view_cart"))

    if action == "increase":
        get_cart_collection().update_one(
            {
                "user_id": session["user_id"],
                "items.product_id": product_id
            },
            {"$inc": {"items.$.quantity": 1}}
        )

    elif item["quantity"] > 1:
        get_cart_collection().update_one(
            {
                "user_id": session["user_id"],
                "items.product_id": product_id
            },
            {"$inc": {"items.$.quantity": -1}}
        )

    else:
        get_cart_collection().update_one(
            {"user_id": session["user_id"]},
            {"$pull": {"items": {"product_id": product_id}}}
        )

    return redirect(url_for("cart.view_cart"))
