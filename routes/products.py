
from flask import Blueprint, render_template, request, abort
from database.connection import get_database
import re

products_bp = Blueprint("products", __name__)

db = get_database()


# 1. Display all products
@products_bp.route("/shop")
def shop():

    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()

    page = request.args.get("page", 1, type=int)
    page = max(page, 1)

    per_page = 12

    query = {}

    # Search products by name, brand or SKU
    if search:
        safe_search = re.escape(search)

        query["$or"] = [
            {"name": {"$regex": safe_search, "$options": "i"}},
            {"brand": {"$regex": safe_search, "$options": "i"}},
            {"sku": {"$regex": safe_search, "$options": "i"}}
        ]

    # Filter by category
    if category:
        query["category_id"] = category

    total_products = db.products.count_documents(query)

    total_pages = (total_products + per_page - 1) // per_page

    page = min(page, max(total_pages, 1))

    products = list(
        db.products.find(query)
        .sort("name", 1)
        .skip((page - 1) * per_page)
        .limit(per_page)
    )

    categories = list(
        db.categories.find().sort("name", 1)
    )

    return render_template(
        "products/listing.html",
        products=products,
        categories=categories,
        search=search,
        selected_category=category,
        page=page,
        total_pages=total_pages,
        total_products=total_products
    )


# 2. Display products by category
@products_bp.route("/shop/category/<category_name>")
def category_products(category_name):

    category_name = category_name.strip()

    return render_template(
        "products/listing.html",
        products=list(
            db.products.find({"category_id": category_name})
            .sort("name", 1)
            .limit(12)
        ),
        categories=list(db.categories.find().sort("name", 1)),
        search="",
        selected_category=category_name,
        page=1,
        total_pages=1,
        total_products=db.products.count_documents(
            {"category_id": category_name}
        )
    )


# 3. Display individual product details
@products_bp.route("/shop/product/<product_id>")
def product_detail(product_id):

    product = db.products.find_one({"_id": product_id})

    if not product:
        abort(404)

    return render_template(
        "products/detail.html",
        product=product
    )
