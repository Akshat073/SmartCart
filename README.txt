SMARTCART DAY 1 STARTER FILES

1. Copy the database folder and requirements.txt into your SmartCart project.
2. Create a data folder in the project root.
3. Copy the Kaggle CSV into data/ and rename it exactly:
   ecommerce_orders_transactions_2026.csv
4. Copy .env.example to .env in the project root.
5. Create and activate a virtual environment:
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
6. Install packages:
   python -m pip install -r requirements.txt
7. Make sure the MongoDB Windows service is running.
8. Test the connection:
   python database/connection.py
9. Import the dataset:
   python database/import_dataset.py

IMPORTANT:
- The importer clears/rebuilds only customers, products, categories, suppliers,
  orders, payments and reviews on each run. It does not delete users.
- The CSV's supplier can vary for the same Product_ID, so supplier is recorded
  on the order item, not as a permanent product attribute.
- The source provides a rating and sentiment for every order row, but no review
  text. Those values are imported as order-linked rating/feedback records.
- Money values are imported as numeric floats for easier MongoDB aggregation.
  For a production financial system, use Decimal128.
