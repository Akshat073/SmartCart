"""Import the SmartCart Kaggle CSV into normalized MongoDB collections.

Run from the SmartCart project root:
    python database/import_dataset.py

The importer clears and rebuilds only the dataset collections listed in
DATA_COLLECTIONS. It does NOT clear the application `users` collection.
"""
import csv
import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
DB_NAME = os.getenv("DB_NAME", "smartcartDB")
CSV_PATH = Path(os.getenv("CSV_PATH", "data/ecommerce_orders_transactions_2026.csv"))
BATCH_SIZE = 1000

DATA_COLLECTIONS = [
    "customers", "products", "categories", "suppliers",
    "orders", "payments", "reviews"
]


def as_text(value):
    value = (value or "").strip()
    return None if value.lower() in {"", "nan", "none", "null"} else value


def as_int(value):
    value = as_text(value)
    return int(value) if value is not None else None


def as_float(value):
    value = as_text(value)
    return float(value) if value is not None else None


def as_bool(value):
    return str(value).strip().lower() in {"true", "1", "yes"}


def as_datetime(date_value, time_value):
    return datetime.strptime(
        f"{date_value.strip()} {time_value.strip()}",
        "%Y-%m-%d %H:%M:%S"
    )


def insert_batches(collection, documents, batch_size=BATCH_SIZE):
    if documents:
        collection.insert_many(documents, ordered=False)


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"CSV not found: {CSV_PATH}\n"
            "Place the Kaggle file at data/ecommerce_orders_transactions_2026.csv"
        )

    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client[DB_NAME]

    try:
        client.admin.command("ping")
        print(f"Connected to MongoDB: {DB_NAME}")

        existing = set(db.list_collection_names())
        if "users" not in existing:
            db.create_collection("users")
        for name in DATA_COLLECTIONS:
            if name not in existing:
                db.create_collection(name)
            else:
                # Safe for repeatable dataset imports; application users are untouched.
                db[name].delete_many({})

        customers = {}
        products = {}
        category_subcategories = defaultdict(set)
        suppliers = set()

        order_batch = []
        payment_batch = []
        review_batch = []
        row_count = 0

        with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            required = {
                "Order_ID", "Order_Date", "Order_Time", "Customer_ID",
                "Product_ID", "Product_Category", "Supplier", "Customer_Rating"
            }
            missing = required - set(reader.fieldnames or [])
            if missing:
                raise ValueError(f"CSV is missing required columns: {sorted(missing)}")

            for row in reader:
                row_count += 1
                customer_id = as_text(row["Customer_ID"])
                product_id = as_text(row["Product_ID"])
                category_name = as_text(row["Product_Category"])
                supplier_name = as_text(row["Supplier"])
                order_id = as_text(row["Order_ID"])
                order_dt = as_datetime(row["Order_Date"], row["Order_Time"])

                customers.setdefault(customer_id, {
                    "_id": customer_id,
                    "customer_name": as_text(row["Customer_Name"]),
                    "age": as_int(row["Customer_Age"]),
                    "gender": as_text(row["Customer_Gender"]),
                    "country": as_text(row["Customer_Country"]),
                    "continent": as_text(row["Customer_Continent"]),
                    "city": as_text(row["Customer_City"]),
                    "region": as_text(row["Customer_Region"]),
                    "segment": as_text(row["Customer_Segment"]),
                    "source": "Kaggle 2026 e-commerce dataset"
                })

                products.setdefault(product_id, {
                    "_id": product_id,
                    "sku": as_text(row["SKU"]),
                    "name": as_text(row["Product_Name"]),
                    "category_id": category_name,
                    "subcategory": as_text(row["Product_Subcategory"]),
                    "brand": as_text(row["Brand"]),
                    "unit_price_usd": as_float(row["Unit_Price_USD"]),
                    "source": "Kaggle 2026 e-commerce dataset"
                })

                category_subcategories[category_name].add(
                    as_text(row["Product_Subcategory"])
                )
                if supplier_name:
                    suppliers.add(supplier_name)

                quantity = as_int(row["Quantity"])
                item = {
                    "product_id": product_id,
                    "sku": as_text(row["SKU"]),
                    "product_name": as_text(row["Product_Name"]),
                    "category_id": category_name,
                    "subcategory": as_text(row["Product_Subcategory"]),
                    "brand": as_text(row["Brand"]),
                    "supplier_id": supplier_name,
                    "quantity": quantity,
                    "unit_price_usd": as_float(row["Unit_Price_USD"]),
                    "gross_sales_usd": as_float(row["Gross_Sales_USD"]),
                    "discount_percentage": as_float(row["Discount_Percentage"]),
                    "discount_amount_usd": as_float(row["Discount_Amount_USD"]),
                    "net_sales_usd": as_float(row["Net_Sales_USD"]),
                    "tax_usd": as_float(row["Tax_USD"])
                }

                order_batch.append({
                    "_id": order_id,
                    "customer_id": customer_id,
                    "order_datetime": order_dt,
                    "order_date": datetime.strptime(row["Order_Date"], "%Y-%m-%d"),
                    "order_time": as_text(row["Order_Time"]),
                    "items": [item],
                    "total_order_value_usd": as_float(row["Total_Order_Value_USD"]),
                    "order_profit_usd": as_float(row["Order_Profit_USD"]),
                    "profit_margin_percentage": as_float(row["Profit_Margin_Percentage"]),
                    "tax_rate_percentage": as_float(row["Tax_Rate_Percentage"]),
                    "shipping_cost_usd": as_float(row["Shipping_Cost_USD"]),
                    "payment_status": as_text(row["Payment_Status"]),
                    "order_status": as_text(row["Order_Status"]),
                    "shipping_method": as_text(row["Shipping_Method"]),
                    "delivery_days": as_int(row["Delivery_Days"]),
                    "return_status": as_text(row["Return_Status"]),
                    "return_reason": as_text(row["Return_Reason"]),
                    "marketing_channel": as_text(row["Marketing_Channel"]),
                    "device_type": as_text(row["Device_Type"]),
                    "coupon_used": as_bool(row["Coupon_Used"]),
                    "coupon_code": as_text(row["Coupon_Code"]),
                    "is_repeat_customer": as_bool(row["Is_Repeat_Customer"]),
                    "sales_region": as_text(row["Sales_Region"]),
                    "warehouse": as_text(row["Warehouse"]),
                    "is_bestseller_product": as_bool(row["Is_Bestseller_Product"]),
                    "is_new_customer": as_bool(row["Is_New_Customer"]),
                    "is_first_order": as_bool(row["Is_First_Order"]),
                    "source": "Kaggle 2026 e-commerce dataset"
                })

                payment_batch.append({
                    "_id": order_id,
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "payment_method": as_text(row["Payment_Method"]),
                    "payment_status": as_text(row["Payment_Status"]),
                    "order_value_usd": as_float(row["Total_Order_Value_USD"]),
                    "order_datetime": order_dt,
                    "source": "Kaggle 2026 e-commerce dataset"
                })

                # The source has a rating and sentiment on every order row;
                # these are imported as order-linked rating/feedback records.
                review_batch.append({
                    "_id": order_id,
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "product_id": product_id,
                    "rating": as_float(row["Customer_Rating"]),
                    "sentiment": as_text(row["Review_Sentiment"]),
                    "source": "Kaggle 2026 e-commerce dataset",
                    "note": "Order-linked rating/sentiment from source data; no review text supplied."
                })

                if len(order_batch) >= BATCH_SIZE:
                    insert_batches(db.orders, order_batch)
                    insert_batches(db.payments, payment_batch)
                    insert_batches(db.reviews, review_batch)
                    order_batch.clear()
                    payment_batch.clear()
                    review_batch.clear()
                    if row_count % 10000 == 0:
                        print(f"Processed {row_count:,} rows...")

        # Insert the final partial batches.
        insert_batches(db.orders, order_batch)
        insert_batches(db.payments, payment_batch)
        insert_batches(db.reviews, review_batch)

        insert_batches(db.customers, list(customers.values()))
        insert_batches(db.products, list(products.values()))

        category_docs = [
            {
                "_id": name,
                "name": name,
                "subcategories": sorted(value for value in subs if value)
            }
            for name, subs in category_subcategories.items()
        ]
        supplier_docs = [{"_id": name, "supplier_name": name} for name in sorted(suppliers)]
        insert_batches(db.categories, category_docs)
        insert_batches(db.suppliers, supplier_docs)

        # Indexes for common application and analytics queries.
        db.customers.create_index("customer_name")
        db.products.create_index("name")
        db.products.create_index("category_id")
        db.products.create_index([("name", "text"), ("brand", "text"), ("subcategory", "text")])
        db.orders.create_index([("customer_id", 1), ("order_datetime", -1)])
        db.orders.create_index("order_status")
        db.orders.create_index("items.product_id")
        db.payments.create_index("payment_status")
        db.reviews.create_index("product_id")

        print("\n========== SMARTCART IMPORT SUMMARY ==========")
        print("CSV rows processed:", f"{row_count:,}")
        for name in ["customers", "products", "categories", "suppliers", "orders", "payments", "reviews"]:
            print(f"{name}: {db[name].count_documents({}):,}")
        print("users: kept separate for future application registrations")
        print("Import completed successfully.")

    finally:
        client.close()


if __name__ == "__main__":
    main()
