
from pymongo import MongoClient
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# MongoDB configuration
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://127.0.0.1:27017/"
)

DB_NAME = os.getenv("DB_NAME", "smartcartDB")

# Create MongoDB client
client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

# Select database
db = client[DB_NAME]


# Function to access database
def get_database():
    return db


# Test connection
if __name__ == "__main__":

    try:
        client.admin.command("ping")

        print("MongoDB Connection Successful!")
        print("Database:", DB_NAME)

        print("Collections:")

        for collection in db.list_collection_names():
            print(collection)

    except Exception as e:
        print("MongoDB Connection Failed:", e)
