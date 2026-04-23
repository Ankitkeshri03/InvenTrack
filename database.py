import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import random

DB_PATH = "data/inventory.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            sku TEXT UNIQUE NOT NULL,
            unit_price REAL NOT NULL,
            reorder_level INTEGER NOT NULL,
            reorder_qty INTEGER NOT NULL,
            supplier_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact TEXT,
            email TEXT,
            location TEXT
        );

        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            last_updated TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        );

        CREATE TABLE IF NOT EXISTS stock_movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            movement_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            note TEXT,
            moved_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        );

        CREATE TABLE IF NOT EXISTS purchase_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            supplier_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT DEFAULT 'Pending',
            ordered_at TEXT DEFAULT CURRENT_TIMESTAMP,
            expected_at TEXT,
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        );
    """)

    conn.commit()

    # Seed if empty
    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        seed_data(conn, c)

    conn.close()

def seed_data(conn, c):
    suppliers = [
        ("TechSource India Pvt Ltd", "+91-9876543210", "orders@techsource.in", "Mumbai"),
        ("OfficeSupply Co", "+91-8765432109", "supply@officesupply.in", "Delhi"),
        ("GlobalParts Distributors", "+91-7654321098", "info@globalparts.in", "Bengaluru"),
        ("QuickStock Logistics", "+91-6543210987", "contact@quickstock.in", "Chennai"),
    ]
    c.executemany("INSERT INTO suppliers (name, contact, email, location) VALUES (?,?,?,?)", suppliers)

    products = [
        # Electronics
        ("Laptop 15.6 inch i5",        "Electronics",    "EL-LAP-001", 52000.0, 10, 20, 1),
        ("Wireless Mouse",              "Electronics",    "EL-MOU-002",  1200.0, 30, 60, 1),
        ("Mechanical Keyboard",         "Electronics",    "EL-KEY-003",  3500.0, 20, 40, 1),
        ("27-inch Monitor",             "Electronics",    "EL-MON-004", 18000.0, 8,  15, 1),
        ("USB-C Hub 7-in-1",            "Electronics",    "EL-HUB-005",  2200.0, 25, 50, 1),
        # Office Supplies
        ("A4 Paper Ream 500 sheets",    "Office Supplies","OS-PAP-006",    350.0, 50, 100, 2),
        ("Ballpoint Pen Box (12 pcs)",  "Office Supplies","OS-PEN-007",    180.0, 40, 80,  2),
        ("Stapler Heavy Duty",          "Office Supplies","OS-STA-008",    450.0, 20, 40,  2),
        ("File Folder A4 (Pack of 10)", "Office Supplies","OS-FOL-009",    220.0, 35, 70,  2),
        # Furniture
        ("Ergonomic Office Chair",      "Furniture",      "FU-CHA-010", 12000.0, 5,  10, 3),
        ("Height Adjustable Desk",      "Furniture",      "FU-DES-011", 18500.0, 3,  6,  3),
        ("3-Drawer Pedestal Cabinet",   "Furniture",      "FU-CAB-012",  7500.0, 5,  10, 3),
        # IT Accessories
        ("Cat6 Network Cable 10m",      "IT Accessories", "IT-CAB-013",    650.0, 30, 60, 4),
        ("Webcam 1080p",                "IT Accessories", "IT-CAM-014",  3800.0, 15, 30, 4),
        ("Surge Protector 6-outlet",    "IT Accessories", "IT-SPR-015",  1100.0, 20, 40, 4),
    ]
    c.executemany("INSERT INTO products (name, category, sku, unit_price, reorder_level, reorder_qty, supplier_id) VALUES (?,?,?,?,?,?,?)", products)

    # Initial stock
    stock_quantities = [18, 45, 30, 12, 60, 120, 95, 28, 70, 8, 4, 7, 55, 22, 38]
    for i, qty in enumerate(stock_quantities, 1):
        c.execute("INSERT INTO stock (product_id, quantity) VALUES (?,?)", (i, qty))

    # Historical movements (last 30 days)
    movement_types = ["IN", "OUT"]
    notes_in = ["Restocked from supplier", "Emergency restock", "Scheduled delivery"]
    notes_out = ["Dispatched to retailer", "Wholesale order", "Direct sale", "Export order"]
    
    random.seed(42)
    movements = []
    base_date = datetime.now() - timedelta(days=30)
    for day in range(30):
        date = base_date + timedelta(days=day)
        num_movements = random.randint(3, 8)
        for _ in range(num_movements):
            pid = random.randint(1, 15)
            mtype = random.choice(movement_types)
            qty = random.randint(5, 40) if mtype == "IN" else random.randint(2, 20)
            note = random.choice(notes_in if mtype == "IN" else notes_out)
            movements.append((pid, mtype, qty, note, date.strftime("%Y-%m-%d %H:%M:%S")))

    c.executemany("INSERT INTO stock_movements (product_id, movement_type, quantity, note, moved_at) VALUES (?,?,?,?,?)", movements)

    # Sample purchase orders
    orders = [
        (1, 1, 50, "Delivered", "2024-01-05", "2024-01-10"),
        (2, 1, 40, "Delivered", "2024-01-08", "2024-01-14"),
        (5, 2, 60, "Delivered", "2024-01-12", "2024-01-18"),
        (11, 4, 120, "Pending", datetime.now().strftime("%Y-%m-%d"), (datetime.now()+timedelta(days=5)).strftime("%Y-%m-%d")),
        (3, 1, 35, "In Transit", "2024-01-20", (datetime.now()+timedelta(days=2)).strftime("%Y-%m-%d")),
    ]
    c.executemany("INSERT INTO purchase_orders (product_id, supplier_id, quantity, status, ordered_at, expected_at) VALUES (?,?,?,?,?,?)", orders)

    conn.commit()

# ── Query helpers ──────────────────────────────────────────────
def get_all_products():
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT p.id, p.name, p.category, p.sku, p.unit_price,
               p.reorder_level, p.reorder_qty, s.name as supplier,
               COALESCE(st.quantity, 0) as current_stock,
               CASE WHEN COALESCE(st.quantity, 0) = 0 THEN 'Out of Stock'
                    WHEN COALESCE(st.quantity, 0) <= p.reorder_level THEN 'Low Stock'
                    ELSE 'In Stock' END as status
        FROM products p
        LEFT JOIN stock st ON p.id = st.product_id
        LEFT JOIN suppliers s ON p.supplier_id = s.id
        ORDER BY p.category, p.name
    """, conn)
    conn.close()
    return df

def get_dashboard_metrics():
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM products")
    total_products = c.fetchone()[0]

    c.execute("""
        SELECT COUNT(*) FROM products p
        LEFT JOIN stock st ON p.id = st.product_id
        WHERE COALESCE(st.quantity, 0) <= p.reorder_level
    """)
    low_stock = c.fetchone()[0]

    c.execute("""
        SELECT COALESCE(SUM(st.quantity * p.unit_price), 0)
        FROM stock st JOIN products p ON st.product_id = p.id
    """)
    total_value = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM purchase_orders WHERE status = 'Pending'")
    pending_orders = c.fetchone()[0]

    c.execute("""
        SELECT COALESCE(SUM(quantity), 0) FROM stock_movements
        WHERE movement_type = 'OUT'
        AND moved_at >= datetime('now', '-7 days')
    """)
    weekly_dispatch = c.fetchone()[0]

    conn.close()
    return {
        "total_products": total_products,
        "low_stock": low_stock,
        "total_value": total_value,
        "pending_orders": pending_orders,
        "weekly_dispatch": weekly_dispatch
    }

def get_stock_movements(days=30):
    conn = get_connection()
    df = pd.read_sql_query(f"""
        SELECT sm.*, p.name as product_name, p.category
        FROM stock_movements sm
        JOIN products p ON sm.product_id = p.id
        WHERE sm.moved_at >= datetime('now', '-{days} days')
        ORDER BY sm.moved_at DESC
    """, conn)
    conn.close()
    return df

def get_category_stock():
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT p.category,
               SUM(COALESCE(st.quantity, 0)) as total_stock,
               COUNT(p.id) as product_count,
               SUM(COALESCE(st.quantity, 0) * p.unit_price) as total_value
        FROM products p
        LEFT JOIN stock st ON p.id = st.product_id
        GROUP BY p.category
    """, conn)
    conn.close()
    return df

def get_movement_trend(days=30):
    conn = get_connection()
    df = pd.read_sql_query(f"""
        SELECT DATE(moved_at) as date,
               movement_type,
               SUM(quantity) as total_qty
        FROM stock_movements
        WHERE moved_at >= datetime('now', '-{days} days')
        GROUP BY DATE(moved_at), movement_type
        ORDER BY date
    """, conn)
    conn.close()
    return df

def get_low_stock_products():
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT p.name, p.category, p.sku,
               COALESCE(st.quantity, 0) as current_stock,
               p.reorder_level, p.reorder_qty,
               s.name as supplier, s.email as supplier_email
        FROM products p
        LEFT JOIN stock st ON p.id = st.product_id
        LEFT JOIN suppliers s ON p.supplier_id = s.id
        WHERE COALESCE(st.quantity, 0) <= p.reorder_level
        ORDER BY current_stock ASC
    """, conn)
    conn.close()
    return df

def get_purchase_orders():
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT po.id, p.name as product, p.category,
               s.name as supplier, po.quantity,
               po.status, po.ordered_at, po.expected_at
        FROM purchase_orders po
        JOIN products p ON po.product_id = p.id
        JOIN suppliers s ON po.supplier_id = s.id
        ORDER BY po.ordered_at DESC
    """, conn)
    conn.close()
    return df

def add_stock_movement(product_id, movement_type, quantity, note):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO stock_movements (product_id, movement_type, quantity, note)
        VALUES (?, ?, ?, ?)
    """, (product_id, movement_type, quantity, note))
    if movement_type == "IN":
        c.execute("""
            UPDATE stock SET quantity = quantity + ?, last_updated = CURRENT_TIMESTAMP
            WHERE product_id = ?
        """, (quantity, product_id))
    else:
        c.execute("""
            UPDATE stock SET quantity = MAX(0, quantity - ?), last_updated = CURRENT_TIMESTAMP
            WHERE product_id = ?
        """, (quantity, product_id))
    conn.commit()
    conn.close()

def add_product(name, category, sku, unit_price, reorder_level, reorder_qty, supplier_id, initial_stock):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO products (name, category, sku, unit_price, reorder_level, reorder_qty, supplier_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (name, category, sku, unit_price, reorder_level, reorder_qty, supplier_id))
    product_id = c.lastrowid
    c.execute("INSERT INTO stock (product_id, quantity) VALUES (?, ?)", (product_id, initial_stock))
    conn.commit()
    conn.close()

def get_suppliers():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM suppliers", conn)
    conn.close()
    return df

def create_purchase_order(product_id, supplier_id, quantity, expected_days=7):
    conn = get_connection()
    c = conn.cursor()
    expected = (datetime.now() + timedelta(days=expected_days)).strftime("%Y-%m-%d")
    c.execute("""
        INSERT INTO purchase_orders (product_id, supplier_id, quantity, expected_at)
        VALUES (?, ?, ?, ?)
    """, (product_id, supplier_id, quantity, expected))
    conn.commit()
    conn.close()

def update_order_status(order_id, new_status):
    conn = get_connection()
    c = conn.cursor()
    if new_status == "Delivered":
        c.execute("SELECT product_id, quantity FROM purchase_orders WHERE id = ?", (order_id,))
        row = c.fetchone()
        if row:
            c.execute("""
                UPDATE stock SET quantity = quantity + ?, last_updated = CURRENT_TIMESTAMP
                WHERE product_id = ?
            """, (row[1], row[0]))
            c.execute("INSERT INTO stock_movements (product_id, movement_type, quantity, note) VALUES (?,?,?,?)",
                      (row[0], "IN", row[1], f"Received from Purchase Order #{order_id}"))
    c.execute("UPDATE purchase_orders SET status = ? WHERE id = ?", (new_status, order_id))
    conn.commit()
    conn.close()
