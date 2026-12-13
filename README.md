# 🛒 SmartCart – Full-Stack E-Commerce Application

A full-stack e-commerce web application developed using **Python, Flask, and MongoDB**, designed to provide a complete online shopping experience with customer authentication, product browsing, shopping cart management, order processing, and administrative analytics.

## 📌 Project Overview

SmartCart is a MongoDB-powered e-commerce application that demonstrates how modern web technologies and NoSQL databases can be integrated to build a scalable and feature-rich online shopping platform.

The application provides two primary interfaces:

- **Customer Interface:** Allows users to register, log in, browse products, manage shopping carts, place orders, and view order history.
- **Admin Interface:** Provides administrative functionality for managing products, customers, orders, and monitoring business performance through an analytics dashboard.

The project uses MongoDB to store and manage structured e-commerce data and Flask to handle backend operations, routing, and application logic.

## ✨ Key Features

### 👤 Customer Module
- User registration and authentication.
- Secure password hashing.
- Product browsing and category filtering.
- Individual product details.
- Add, update, and remove cart items.
- Checkout and Cash on Delivery (COD).
- Order placement and order history.
- Order status viewing.
- Customer dashboard.

### 🛠️ Admin Module
- Administrative authentication.
- Product management.
- Customer management.
- Order management and status updates.
- Sales and business analytics.
- Dashboard with interactive charts and summary cards.

### 🗄️ Database Management
- MongoDB database integration using PyMongo.
- Multiple collections for managing e-commerce entities.
- Dataset import and database initialization.
- Document-based data storage and retrieval.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MongoDB | NoSQL database |
| PyMongo | MongoDB connectivity |
| HTML5 | Frontend structure |
| CSS3 | Styling |
| JavaScript | Client-side functionality |
| Bootstrap | Responsive UI |
| Chart.js | Dashboard visualizations |
| Jinja2 | Dynamic HTML templates |
| Werkzeug | Password hashing |

## 🗂️ Database Architecture

The project uses a MongoDB database named `smartcartDB`.

| Collection | Documents |
|---|---:|
| customers | 69,728 |
| products | 10,000 |
| categories | 20 |
| suppliers | 9 |
| orders | 200,000 |
| payments | 200,000 |
| reviews | 200,000 |
| users | Application registrations |

**Total imported dataset documents: 669,757**, excluding application user registrations.

## 📊 Dataset

The application uses an e-commerce orders and transactions dataset containing customer, product, order, payment, and review information.

**Dataset Source:** [E-Commerce Orders and Transactions 2026 – Kaggle](https://www.kaggle.com/datasets/datascikhan/e-commerce-orders-and-transactions-2026-dataset)

The dataset was imported into MongoDB and organized into separate collections to support application functionality and data retrieval.

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/SmartCart.git
cd SmartCart
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```env
MONGO_URI=mongodb://127.0.0.1:27017/
DB_NAME=smartcartDB
SECRET_KEY=your_secret_key
```

Make sure MongoDB Server is installed and running locally, or configure the connection string for your MongoDB deployment.

### 5. Import the Dataset

Download the dataset from Kaggle and place the CSV file inside the `data/` directory.

Run:

```bash
python database/import_dataset.py
```

This initializes the dataset collections in MongoDB.

**Note:** Application users are stored separately from the imported dataset.

### 6. Run the Application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000/
```

## 📸 Application Screenshots

Screenshots of the application will be added here to demonstrate its user interface and functionality.

| Module | Preview |
|---|---|
| Homepage | Coming Soon |
| Customer Dashboard | Coming Soon |
| Product Listing | Coming Soon |
| Shopping Cart | Coming Soon |
| Admin Dashboard | Coming Soon |
| Order Management | Coming Soon |

## 🔐 Security

- Password hashing using Werkzeug.
- Environment-based configuration.
- Separation of application credentials from source code.
- Role-based access for customer and administrator interfaces.

## 🚧 Future Enhancements

- Integration with online payment gateways.
- Real-time inventory management.
- Product recommendation system.
- Email and order notifications.
- Enhanced analytics and reporting.
- Deployment using cloud infrastructure.

## 🎯 Learning Outcomes

Through this project, I gained practical experience in:

- Developing backend applications using Flask.
- Designing and managing MongoDB collections.
- Implementing CRUD operations using PyMongo.
- Building authentication and authorization workflows.
- Integrating frontend and backend components.
- Developing interactive administrative dashboards.
- Working with large-scale e-commerce datasets.

## 👨‍💻 Author

**Akshat Kumar**

B.Tech – Computer Science and Engineering

Lovely Professional University

---

⭐ If you find this project interesting, consider giving the repository a star!
