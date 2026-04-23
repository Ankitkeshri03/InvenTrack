# 📦 InvenTrack — Inventory Management System

An end-to-end **Inventory Management System** built with Python, Streamlit, SQLite, and Plotly. Works for any product category — electronics, office supplies, furniture, IT accessories, or any other domain.

## 🚀 Features

| Module | Description |
|--------|-------------|
| 📊 Dashboard | Real-time KPIs, stock trends, category breakdown |
| 📦 Inventory | Full product list with search, filter, and CSV export |
| 🔄 Stock Movement | Record inbound (restock) and outbound (dispatch) transactions |
| 🚨 Low Stock Alerts | Products below reorder level with one-click PO creation |
| 📋 Purchase Orders | Track supplier orders, update delivery status |
| ➕ Add Product | Register new SKUs into the system |
| 📈 Analytics | Deep-dive charts — movement trends, value analysis, treemaps |

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **Backend:** Python
- **Database:** SQLite (via sqlite3)
- **Data Processing:** Pandas
- **Visualizations:** Plotly Express

## ▶️ How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`

## 📁 Project Structure

```
inventory_dashboard/
├── app.py              # Main Streamlit application (all 7 pages)
├── database.py         # SQLite schema, seed data, and query helpers
├── requirements.txt    # Python dependencies
├── data/
│   └── inventory.db    # Auto-created on first run
└── README.md
```

## 🏭 Sample Data

The app auto-seeds realistic generic data on first run:
- **15 products** across 4 categories (Electronics, Office Supplies, Furniture, IT Accessories)
- **4 suppliers** with contact details
- **30 days** of historical stock movements
- **5 purchase orders** in various statuses

## 💡 How to Use

1. **Dashboard** — Get an overview of your entire inventory at a glance
2. **Low Stock Alerts** — See what needs reordering; click "Create PO" to auto-generate a purchase order
3. **Stock Movement** — Record every incoming delivery or outgoing dispatch
4. **Purchase Orders** — Update order status to "Delivered" and stock updates automatically
5. **Analytics** — Analyse trends, top-moving products, and inventory value

## 🎯 Resume Description

> Built an inventory management and supply chain dashboard for a manufacturing use-case using Python, Streamlit, SQLite, and Plotly. Implemented real-time stock tracking, automated low-inventory alerts, reorder prediction, and purchase order management. Designed 7 interactive modules including analytics dashboards with category-wise stock analysis, movement trend charts, and inventory value treemaps.


Deployed : -
