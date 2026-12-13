import uuid
from flask import (
    Blueprint, render_template, redirect,
    url_for, session, request, flash
)
from database.connection import get_database

from datetime import datetime, timezone

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

db = get_database()


# ADMIN DASHBOARD
@admin_bp.route("/dashboard")
def dashboard():

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    total_customers = db.users.count_documents({
        "role": "customer"
    })

    total_products = db.products.count_documents({})

    total_orders = db.orders.count_documents({
    "user_id": {"$exists": True}
})

    sales_result = list(db.orders.aggregate([
    {"$match": {"user_id": {"$exists": True}}},
    {"$group": {
        "_id": None,
        "total_sales": {"$sum": "$total_amount"}
    }}
]))

    total_sales = (
        sales_result[0]["total_sales"]
        if sales_result else 0
    )

    return render_template(
        "admin_dashboard.html",
        total_customers=total_customers,
        total_products=total_products,
        total_orders=total_orders,
        total_sales=round(total_sales, 2)
    )


    # VIEW ALL CUSTOMERS
@admin_bp.route("/customers")
def customers():

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    search = request.args.get("search", "").strip()

    query = {"role": "customer"}

    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}}
        ]

    customers_list = list(
        db.users.find(query).sort("created_at", -1)
    )

    return render_template(
        "admin_customers.html",
        customers=customers_list,
        search=search
    )


# ACTIVATE / DEACTIVATE CUSTOMER
@admin_bp.route("/customers/toggle-status/<customer_id>", methods=["POST"])
def toggle_customer_status(customer_id):

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        customer = db.users.find_one({
            "_id": ObjectId(customer_id),
            "role": "customer"
        })
    except InvalidId:
        flash("Invalid customer ID.", "danger")
        return redirect(url_for("admin.customers"))

    if not customer:
        flash("Customer not found.", "danger")
        return redirect(url_for("admin.customers"))

    new_status = (
        "Inactive"
        if customer.get("status") == "Active"
        else "Active"
    )

    db.users.update_one(
        {"_id": customer["_id"]},
        {"$set": {"status": new_status}}
    )

    flash(
        f"Customer status changed to {new_status}.",
        "success"
    )

    return redirect(url_for("admin.customers"))


    
# =====================================
# ADMIN PRODUCT MANAGEMENT
# =====================================

# VIEW AND SEARCH PRODUCTS
@admin_bp.route("/products")
def manage_products():

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    search = request.args.get("search", "").strip()

    query = {}

    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"brand": {"$regex": search, "$options": "i"}},
            {"sku": {"$regex": search, "$options": "i"}}
        ]

    products_list = list(
        db.products.find(query).sort("name", 1).limit(100)
    )

    total_products = db.products.count_documents(query)

    return render_template(
        "admin_products.html",
        products=products_list,
        search=search,
        total_products=total_products
    )

    
# ADD NEW PRODUCT
@admin_bp.route("/products/add", methods=["GET", "POST"])
def add_product():

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        sku = request.form.get("sku", "").strip()
        name = request.form.get("name", "").strip()
        brand = request.form.get("brand", "").strip()
        category_id = request.form.get("category_id", "").strip()
        subcategory = request.form.get("subcategory", "").strip()
        price = request.form.get("unit_price_usd", "").strip()

        if not all([sku, name, brand, category_id, price]):
            flash("Please fill in all required fields.", "danger")
            return redirect(url_for("admin.add_product"))

        try:
            price = float(price)
            if price <= 0:
                raise ValueError
        except ValueError:
            flash("Please enter a valid price greater than zero.", "danger")
            return redirect(url_for("admin.add_product"))

        if db.products.find_one({"sku": sku}):
            flash("This SKU already exists.", "danger")
            return redirect(url_for("admin.add_product"))

        product = {
            "_id": "PROD-NEW-" + uuid.uuid4().hex[:8].upper(),
            "sku": sku,
            "name": name,
            "category_id": category_id,
            "subcategory": subcategory,
            "brand": brand,
            "unit_price_usd": round(price, 2),
            "source": "SmartCart Admin"
        }

        db.products.insert_one(product)

        flash("Product added successfully!", "success")
        return redirect(url_for("admin.manage_products"))

    return render_template("admin_add_product.html")



# EDIT EXISTING PRODUCT
@admin_bp.route("/products/edit/<product_id>", methods=["GET", "POST"])
def edit_product(product_id):

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    product = db.products.find_one({"_id": product_id})

    if not product:
        flash("Product not found.", "danger")
        return redirect(url_for("admin.manage_products"))

    if request.method == "POST":

        sku = request.form.get("sku", "").strip()
        name = request.form.get("name", "").strip()
        brand = request.form.get("brand", "").strip()
        category_id = request.form.get("category_id", "").strip()
        subcategory = request.form.get("subcategory", "").strip()
        price = request.form.get("unit_price_usd", "").strip()

        if not all([sku, name, brand, category_id, price]):
            flash("Please fill in all required fields.", "danger")
            return redirect(
                url_for("admin.edit_product", product_id=product_id)
            )

        try:
            price = float(price)
            if price <= 0:
                raise ValueError
        except ValueError:
            flash("Enter a valid price greater than zero.", "danger")
            return redirect(
                url_for("admin.edit_product", product_id=product_id)
            )

        duplicate_sku = db.products.find_one({
            "sku": sku,
            "_id": {"$ne": product_id}
        })

        if duplicate_sku:
            flash("This SKU is already used by another product.", "danger")
            return redirect(
                url_for("admin.edit_product", product_id=product_id)
            )

        db.products.update_one(
            {"_id": product_id},
            {"$set": {
                "sku": sku,
                "name": name,
                "brand": brand,
                "category_id": category_id,
                "subcategory": subcategory,
                "unit_price_usd": round(price, 2)
            }}
        )

        flash("Product updated successfully!", "success")
        return redirect(url_for("admin.manage_products"))

    return render_template(
        "admin_edit_product.html",
        product=product
    )



# DELETE PRODUCT
@admin_bp.route("/products/delete/<product_id>", methods=["POST"])
def delete_product(product_id):

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    product = db.products.find_one({"_id": product_id})

    if not product:
        flash("Product not found.", "danger")
        return redirect(url_for("admin.manage_products"))

    db.products.delete_one({"_id": product_id})

    flash("Product deleted successfully!", "success")

    return redirect(url_for("admin.manage_products"))



# ==========================================
# ADMIN ORDER MANAGEMENT
# ==========================================

@admin_bp.route("/orders")
def manage_orders():

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    # Show only orders created through SmartCart
    query = {
        "user_id": {"$exists": True}
    }

    # Search by order number or customer email
    search = request.args.get("search", "").strip()

    if search:
        query["$or"] = [
            {"order_number": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}}
        ]

    orders = list(
        db.orders.find(query)
        .sort("created_at", -1)
        .limit(100)
    )

    total_orders = db.orders.count_documents(query)

    return render_template(
        "admin_orders.html",
        orders=orders,
        total_orders=total_orders,
        search=search
    )


# UPDATE ORDER STATUS
@admin_bp.route("/orders/update-status/<order_number>", methods=["POST"])
def update_order_status(order_number):

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    allowed_statuses = [
        "Pending",
        "Processing",
        "Shipped",
        "Delivered",
        "Cancelled"
    ]

    new_status = request.form.get("order_status", "").strip()

    if new_status not in allowed_statuses:
        flash("Invalid order status.", "danger")
        return redirect(url_for("admin.manage_orders"))

    result = db.orders.update_one(
        {
            "order_number": order_number,
            "user_id": {"$exists": True}
        },
        {
            "$set": {
                "order_status": new_status,
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    if result.matched_count:
        flash(
            f"Order {order_number} status updated to {new_status}.",
            "success"
        )
    else:
        flash("Order not found.", "danger")

    return redirect(url_for("admin.manage_orders"))



# ==========================================
# ADMIN SALES ANALYTICS
# ==========================================

@admin_bp.route("/analytics")
def sales_analytics():

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    # Only SmartCart-created orders
    match_query = {
        "user_id": {"$exists": True}
    }

    # OVERALL BUSINESS PERFORMANCE
    overall_result = list(db.orders.aggregate([
        {"$match": match_query},
        {
            "$group": {
                "_id": None,
                "total_orders": {"$sum": 1},
                "total_revenue": {"$sum": "$total_amount"},
                "average_order_value": {"$avg": "$total_amount"}
            }
        }
    ]))

    if overall_result:
        overall = overall_result[0]
    else:
        overall = {
            "total_orders": 0,
            "total_revenue": 0,
            "average_order_value": 0
        }

    # MONTHLY REVENUE
    monthly_sales = list(db.orders.aggregate([
        {"$match": match_query},
        {
            "$group": {
                "_id": {
                    "year": {"$year": "$created_at"},
                    "month": {"$month": "$created_at"}
                },
                "revenue": {"$sum": "$total_amount"},
                "orders": {"$sum": 1}
            }
        },
        {"$sort": {"_id.year": 1, "_id.month": 1}}
    ]))

    # TOP 5 BEST-SELLING PRODUCTS
    top_products = list(db.orders.aggregate([
        {"$match": match_query},
        {"$unwind": "$items"},
        {
            "$group": {
                "_id": "$items.name",
                "product_id": {"$first": "$items.product_id"},
                "brand": {"$first": "$items.brand"},
                "quantity_sold": {"$sum": "$items.quantity"},
                "revenue": {
                    "$sum": {
                        "$multiply": [
                            "$items.unit_price",
                            "$items.quantity"
                        ]
                    }
                }
            }
        },
        {"$sort": {"quantity_sold": -1}},
        {"$limit": 5}
    ]))

    # REVENUE BY PRODUCT CATEGORY
    revenue_by_category = list(db.orders.aggregate([
        {"$match": match_query},
        {"$unwind": "$items"},
        {
            "$lookup": {
                "from": "products",
                "localField": "items.product_id",
                "foreignField": "_id",
                "as": "product_info"
            }
        },
        {"$unwind": "$product_info"},
        {
            "$group": {
                "_id": "$product_info.category_id",
                "revenue": {
                    "$sum": {
                        "$multiply": [
                            "$items.unit_price",
                            "$items.quantity"
                        ]
                    }
                }
            }
        },
        {"$sort": {"revenue": -1}}
    ]))

    # SEND DATA TO ANALYTICS TEMPLATE
    return render_template(
        "admin_analytics.html",
        overall=overall,
        monthly_sales=monthly_sales,
        top_products=top_products,
        revenue_by_category=revenue_by_category
    )



