import streamlit as st
import pandas as pd
import plotly.express as px
from database import (
    init_db, get_all_products, get_dashboard_metrics, get_stock_movements,
    get_category_stock, get_movement_trend, get_low_stock_products,
    get_purchase_orders, add_stock_movement, add_product,
    get_suppliers, create_purchase_order, update_order_status
)
from datetime import datetime

PAGE_OPTIONS = [
    "📊 Dashboard",
    "📦 Inventory",
    "🔄 Stock Movement",
    "🚨 Low Stock Alerts",
    "📋 Purchase Orders",
    "➕ Add Product",
    "📈 Analytics",
]


def render_page_title(title, subtitle):
    """Show the same title card style on every page."""
    st.markdown(
        f"""
        <div class='page-title'>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def format_last_updated():
    """Format the sidebar timestamp in one place."""
    return datetime.now().strftime("%d %b %Y, %H:%M")


def color_status_cell(value):
    """Color-code inventory status values inside the table."""
    if value == "Low Stock":
        return "background-color: #fde8e8; color: #c0392b; font-weight: bold"
    if value == "Out of Stock":
        return "background-color: #f8d7da; color: #721c24; font-weight: bold"
    return "background-color: #e8f8f0; color: #27ae60; font-weight: bold"


def color_movement_type(value):
    """Highlight inbound and outbound movement rows."""
    return "color: #27ae60; font-weight: bold" if value == "IN" else "color: #e74c3c; font-weight: bold"


def apply_chart_theme(fig, height, *, xaxis_title=None, yaxis_title=None, show_legend=True):
    """Apply one readable Plotly theme across all charts."""
    fig.update_layout(
        height=height,
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        font=dict(color="#172033", size=13),
        title_font=dict(color="#172033", size=20),
        legend=dict(
            bgcolor="rgba(255,255,255,0.92)",
            bordercolor="#d9dee7",
            borderwidth=1,
            font=dict(color="#172033"),
        ),
        margin=dict(l=10, r=10, t=48, b=10),
        showlegend=show_legend,
    )
    fig.update_xaxes(
        title_text=xaxis_title,
        gridcolor="#e8edf4",
        zerolinecolor="#d9dee7",
        tickfont=dict(color="#172033"),
        title_font=dict(color="#172033"),
    )
    fig.update_yaxes(
        title_text=yaxis_title,
        gridcolor="#e8edf4",
        zerolinecolor="#d9dee7",
        tickfont=dict(color="#172033"),
        title_font=dict(color="#172033"),
    )
    return fig


# ── Login ────────────────────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.set_page_config(page_title="Login", page_icon="🔐", layout="centered")
    st.title("🔐 Inventory Login")
    password = st.text_input("Enter Password", type="password")
    if st.button("Login"):
        if password == "Ankit123":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Incorrect password. Try again.")
    st.stop()
# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Inventory Management System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CSS Styling ──────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #f5f7fa; }
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    :root {
        --surface-black: #111111;
        --surface-black-soft: #1b1b1b;
        --surface-border: #2d2d2d;
        --action-red: #c62828;
        --action-red-hover: #a61f1f;
        --surface-text: #ffffff;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #ffffff !important;
    }
    [data-testid="stSidebar"] .stRadio > div { gap: 6px; }
    [data-testid="stSidebar"] div[role="radiogroup"] label {
        color: #ffffff !important;
        opacity: 1 !important;
        font-size: 1rem !important;
        font-weight: 500 !important;
        display: flex !important;
        align-items: center !important;
        gap: 0.5rem !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] label p,
    [data-testid="stSidebar"] div[role="radiogroup"] label span,
    [data-testid="stSidebar"] div[role="radiogroup"] label div {
        color: #ffffff !important;
        opacity: 1 !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label {
        margin: 0.15rem 0 !important;
    }

    /* Main content typography */
    .main h2, .main h3, .main h4, .main label, .main .stCaption,
    .main div[data-testid="stWidgetLabel"],
    .main div[data-testid="stMarkdownContainer"] p,
    .main div[data-testid="stMarkdownContainer"] li,
    .main div[data-testid="stMetricLabel"],
    .main div[data-testid="stMetricValue"] {
        color: #172033 !important;
    }
    .main small, .main .stCaption {
        color: #5b6475 !important;
    }
    
    /* Metric cards */
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 20px 24px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        border-left: 5px solid #0f3460;
        margin-bottom: 10px;
    }
    .metric-card.danger { border-left-color: #e74c3c; }
    .metric-card.success { border-left-color: #27ae60; }
    .metric-card.warning { border-left-color: #f39c12; }
    .metric-card.info { border-left-color: #2980b9; }
    .metric-label { font-size: 13px; color: #666; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px; }
    .metric-value { font-size: 32px; font-weight: 700; color: #1a1a2e; line-height: 1.2; }
    .metric-sub { font-size: 12px; color: #999; margin-top: 4px; }
    
    /* Section headers */
    .section-header {
        background: white;
        border-radius: 10px;
        padding: 14px 20px;
        margin: 16px 0 12px 0;
        box-shadow: 0 1px 6px rgba(0,0,0,0.06);
        border-bottom: 3px solid #0f3460;
    }
    .section-header h3 { margin: 0; color: #1a1a2e; font-size: 18px; }
    
    /* Status badges */
    .badge-low { background: #fde8e8; color: #c0392b; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; }
    .badge-ok { background: #e8f8f0; color: #27ae60; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; }
    .badge-pending { background: #fef9e7; color: #e67e22; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; }

    /* Page title */
    .page-title {
        background: linear-gradient(135deg, #1a1a2e, #0f3460);
        color: white;
        padding: 20px 28px;
        border-radius: 14px;
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(15,52,96,0.3);
    }
    .page-title,
    .page-title h1,
    .page-title p {
        color: #ffffff !important;
    }
    .page-title h1 { margin: 0; font-size: 26px; }
    .page-title p {
        margin: 4px 0 0 0;
        opacity: 1;
        font-size: 14px;
        color: rgba(255,255,255,0.92) !important;
    }
    
    /* Alert box */
    .alert-box {
        background: #fde8e8;
        border: 1px solid #f5c6cb;
        border-radius: 10px;
        padding: 14px 18px;
        margin: 8px 0;
    }
    
    /* Chart containers */
    .chart-container {
        background: white;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    }

    div[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }
    .stButton button {
        background: var(--action-red) !important;
        border: 1px solid var(--action-red) !important;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s;
        color: var(--surface-text) !important;
    }
    .stButton button p,
    .stButton button span {
        color: var(--surface-text) !important;
        opacity: 1 !important;
    }
    .stButton button:hover {
        background: var(--action-red-hover) !important;
        border-color: var(--action-red-hover) !important;
        transform: translateY(-1px);
        box-shadow: 0 6px 14px rgba(198, 40, 40, 0.25);
    }
    .stButton button:focus,
    .stButton button:focus-visible {
        box-shadow: 0 0 0 0.2rem rgba(198, 40, 40, 0.25) !important;
    }

    /* Dark widget surfaces */
    .stSelectbox > div > div,
    .stTextInput > div > div,
    .stNumberInput > div > div,
    .stTextArea > div > div,
    .stDateInput > div > div,
    .stTimeInput > div > div,
    .stMultiSelect > div > div {
        background: var(--surface-black) !important;
        color: var(--surface-text) !important;
        border: 1px solid var(--surface-border) !important;
        border-radius: 8px;
    }
    .stSelectbox input,
    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea,
    .stDateInput input,
    .stTimeInput input,
    .stMultiSelect input,
    .stSelectbox div[data-baseweb="select"] *,
    .stMultiSelect div[data-baseweb="select"] * {
        color: var(--surface-text) !important;
    }
    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {
        color: #b8b8b8 !important;
        opacity: 1 !important;
    }
    .stNumberInput button,
    .stDateInput button,
    .stTimeInput button {
        background: var(--surface-black-soft) !important;
        color: var(--surface-text) !important;
        border-color: var(--surface-border) !important;
    }
    div[data-baseweb="popover"] div[role="listbox"] {
        background: var(--surface-black) !important;
        color: var(--surface-text) !important;
        border: 1px solid var(--surface-border) !important;
    }
    div[data-baseweb="popover"] div[role="option"] {
        color: var(--surface-text) !important;
        background: transparent !important;
    }
    div[data-baseweb="popover"] div[role="option"][aria-selected="true"],
    div[data-baseweb="popover"] div[role="option"]:hover {
        background: #242424 !important;
    }

    /* Keep tabs and form labels visible on light pages */
    button[data-baseweb="tab"] {
        background: var(--surface-black) !important;
        color: var(--surface-text) !important;
        border: 1px solid var(--surface-border) !important;
        font-weight: 600 !important;
        border-radius: 8px 8px 0 0 !important;
        opacity: 1 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background: #000000 !important;
        color: var(--surface-text) !important;
        border-bottom-color: #000000 !important;
        box-shadow: inset 0 -3px 0 var(--action-red) !important;
    }
    button[data-baseweb="tab"] p,
    button[data-baseweb="tab"] span,
    button[data-baseweb="tab"] div {
        color: var(--surface-text) !important;
        opacity: 1 !important;
    }

    /* Download button uses the same strong contrast */
    div[data-testid="stDownloadButton"] button,
    div[data-testid="stDownloadButton"] button p,
    div[data-testid="stDownloadButton"] button span {
        background: var(--action-red) !important;
        color: var(--surface-text) !important;
        border-color: var(--action-red) !important;
        opacity: 1 !important;
    }

    /* Radio labels need explicit contrast on light background */
    div[data-testid="stRadio"] label,
    div[role="radiogroup"] label,
    div[role="radiogroup"] p {
        color: #172033 !important;
        opacity: 1 !important;
    }

    /* Plotly modebar and chart wrapper contrast */
    div[data-testid="stPlotlyChart"] {
        background: #ffffff;
        border-radius: 12px;
    }
    .js-plotly-plot .plotly .modebar {
        background: rgba(255,255,255,0.94) !important;
        border-radius: 8px !important;
    }

    /* Purchase order cards */
    .po-card {
        border-radius: 10px;
        padding: 14px 18px;
        margin: 6px 0;
        border-left: 4px solid #0f3460;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
    }
    .po-card,
    .po-card strong,
    .po-card span,
    .po-card b {
        color: #172033 !important;
        opacity: 1 !important;
    }
    .po-card .po-meta {
        color: #334155 !important;
        font-size: 13px;
    }

    div[data-testid="stAlert"] {
        color: #172033 !important;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ── Init DB ──────────────────────────────────────────────────
init_db()

# ── Sidebar ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📦 InvenTrack")
    st.markdown("### Inventory System")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        PAGE_OPTIONS,
        label_visibility="collapsed"
    )
    st.markdown("---")
    st.markdown(f"<small style='color:#aaa'>Last updated:<br>{format_last_updated()}</small>", unsafe_allow_html=True)

page_name = page.split(" ", 1)[1]

# ════════════════════════════════════════════════════════════
# PAGE 1: DASHBOARD
# ════════════════════════════════════════════════════════════
if page_name == "Dashboard":
    render_page_title("📊 Inventory Dashboard", "InvenTrack — Real-time inventory & supply chain overview")

    metrics = get_dashboard_metrics()

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-label'>Total Products</div>
            <div class='metric-value'>{metrics['total_products']}</div>
            <div class='metric-sub'>Active SKUs</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class='metric-card danger'>
            <div class='metric-label'>Low Stock</div>
            <div class='metric-value' style='color:#e74c3c'>{metrics['low_stock']}</div>
            <div class='metric-sub'>Need reorder</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        val = f"₹{metrics['total_value']:,.0f}"
        st.markdown(f"""<div class='metric-card success'>
            <div class='metric-label'>Inventory Value</div>
            <div class='metric-value' style='color:#27ae60;font-size:22px'>{val}</div>
            <div class='metric-sub'>Current stock worth</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class='metric-card warning'>
            <div class='metric-label'>Pending Orders</div>
            <div class='metric-value' style='color:#f39c12'>{metrics['pending_orders']}</div>
            <div class='metric-sub'>Awaiting delivery</div>
        </div>""", unsafe_allow_html=True)
    with c5:
        st.markdown(f"""<div class='metric-card info'>
            <div class='metric-label'>Weekly Dispatch</div>
            <div class='metric-value' style='color:#2980b9'>{metrics['weekly_dispatch']}</div>
            <div class='metric-sub'>Units out (7 days)</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([1.2, 1])

    with col1:
        trend_df = get_movement_trend(30)
        if not trend_df.empty:
            fig = px.line(trend_df, x="date", y="total_qty", color="movement_type",
                          title="📈 Stock Movement — Last 30 Days",
                          color_discrete_map={"IN": "#27ae60", "OUT": "#e74c3c"},
                          labels={"total_qty": "Units", "date": "Date", "movement_type": "Type"})
            apply_chart_theme(fig, 320, xaxis_title="Date", yaxis_title="Units")
            fig.update_layout(legend_title="Movement")
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        cat_df = get_category_stock()
        if not cat_df.empty:
            fig2 = px.pie(cat_df, values="total_stock", names="category",
                          title="🏷️ Stock by Category",
                          color_discrete_sequence=["#0f3460", "#e94560", "#27ae60", "#f39c12", "#2980b9"])
            apply_chart_theme(fig2, 320)
            st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        cat_df2 = get_category_stock()
        if not cat_df2.empty:
            fig3 = px.bar(cat_df2, x="category", y="total_value",
                          title="💰 Inventory Value by Category",
                          color="category",
                          color_discrete_sequence=["#0f3460", "#e94560", "#27ae60", "#f39c12"])
            apply_chart_theme(fig3, 280, xaxis_title="Category", yaxis_title="Inventory Value", show_legend=False)
            fig3.update_yaxes(tickprefix="₹")
            st.plotly_chart(fig3, use_container_width=True)

    with col4:
        low_df = get_low_stock_products()
        if not low_df.empty:
            fig4 = px.bar(low_df.head(8), x="current_stock", y="name",
                          orientation="h", title="🚨 Low Stock Items",
                          color="current_stock", color_continuous_scale=["#e74c3c", "#f39c12"])
            apply_chart_theme(fig4, 280, xaxis_title="Units", yaxis_title="")
            st.plotly_chart(fig4, use_container_width=True)

# ════════════════════════════════════════════════════════════
# PAGE 2: INVENTORY
# ════════════════════════════════════════════════════════════
elif page_name == "Inventory":
    render_page_title("📦 Inventory Management", "Complete product stock overview with filters and export")

    products_df = get_all_products()

    col1, col2, col3 = st.columns([1.5, 1.5, 1])
    with col1:
        search = st.text_input("🔍 Search product / SKU", "")
    with col2:
        cats = ["All"] + sorted(products_df["category"].unique().tolist())
        selected_cat = st.selectbox("Filter by Category", cats)
    with col3:
        status_filter = st.selectbox("Filter by Status", ["All", "In Stock", "Low Stock", "Out of Stock"])

    filtered = products_df.copy()
    if search:
        filtered = filtered[filtered["name"].str.contains(search, case=False) |
                            filtered["sku"].str.contains(search, case=False)]
    if selected_cat != "All":
        filtered = filtered[filtered["category"] == selected_cat]
    if status_filter != "All":
        filtered = filtered[filtered["status"] == status_filter]

    total_val = (filtered["current_stock"] * filtered["unit_price"]).sum()
    st.markdown(f"**{len(filtered)} products** | Total Value: **₹{total_val:,.0f}**")

    display_cols = ["name", "category", "sku", "unit_price", "current_stock",
                    "reorder_level", "reorder_qty", "supplier", "status"]
    styled = filtered[display_cols].style.applymap(color_status_cell, subset=["status"])
    styled = styled.format({"unit_price": "₹{:.0f}"})
    st.dataframe(styled, use_container_width=True, height=420)

    # Export
    csv = filtered[display_cols].to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Export to CSV", csv, "inventory_report.csv", "text/csv")

# ════════════════════════════════════════════════════════════
# PAGE 3: STOCK MOVEMENT
# ════════════════════════════════════════════════════════════
elif page_name == "Stock Movement":
    render_page_title("🔄 Stock Movement", "Record inbound (IN) and outbound (OUT) stock transactions")

    col1, col2 = st.columns([1, 1.4])

    with col1:
        st.markdown("### ➕ Record Movement")
        products_df = get_all_products()
        product_options = dict(zip(products_df["name"] + " (" + products_df["sku"] + ")", products_df["id"]))
        selected_product = st.selectbox("Select Product", list(product_options.keys()))
        movement_type = st.radio("Movement Type", ["IN (Restock)", "OUT (Dispatch)"], horizontal=True)
        quantity = st.number_input("Quantity", min_value=1, max_value=10000, value=10)
        note = st.text_input("Note / Reason", placeholder="e.g. Dispatched to Delhi retailer")

        if st.button("✅ Record Movement", use_container_width=True):
            pid = product_options[selected_product]
            mtype = "IN" if "IN" in movement_type else "OUT"
            if mtype == "OUT":
                stock_val = products_df[products_df["id"] == pid]["current_stock"].values[0]
                if quantity > stock_val:
                    st.error(f"❌ Not enough stock! Available: {stock_val} units")
                    st.stop()
            add_stock_movement(pid, mtype, quantity, note or f"{mtype} movement")
            st.success(f"✅ Recorded {mtype} of {quantity} units for {selected_product.split('(')[0].strip()}")
            st.rerun()

    with col2:
        st.markdown("### 📋 Recent Movements")
        days = st.slider("Show last N days", 7, 90, 30)
        movements_df = get_stock_movements(days)
        if not movements_df.empty:
            movements_df["moved_at"] = pd.to_datetime(movements_df["moved_at"]).dt.strftime("%d %b, %H:%M")
            display = movements_df[["moved_at", "product_name", "category", "movement_type", "quantity", "note"]]
            display.columns = ["Time", "Product", "Category", "Type", "Qty", "Note"]
            st.dataframe(display.style.applymap(color_movement_type, subset=["Type"]), use_container_width=True, height=400)

# ════════════════════════════════════════════════════════════
# PAGE 4: LOW STOCK ALERTS
# ════════════════════════════════════════════════════════════
elif page_name == "Low Stock Alerts":
    render_page_title("🚨 Low Stock Alerts", "Products at or below reorder level — action required")

    low_df = get_low_stock_products()

    if low_df.empty:
        st.success("✅ All products are sufficiently stocked. No alerts at this time.")
    else:
        st.error(f"⚠️ **{len(low_df)} products** require immediate attention!")
        st.markdown("<br>", unsafe_allow_html=True)

        for _, row in low_df.iterrows():
            shortage = row["reorder_level"] - row["current_stock"]
            pct = int((row["current_stock"] / max(row["reorder_level"], 1)) * 100)
            col1, col2, col3, col4, col5 = st.columns([2.5, 1, 1, 1, 1.5])
            with col1:
                st.markdown(f"**{row['name']}**")
                st.caption(f"SKU: {row['sku']} | Supplier: {row['supplier']}")
            with col2:
                st.metric("Current", row["current_stock"])
            with col3:
                st.metric("Reorder At", row["reorder_level"])
            with col4:
                st.metric("Shortage", shortage, delta=f"-{shortage}", delta_color="inverse")
            with col5:
                suppliers_df = get_suppliers()
                supplier_map = dict(zip(suppliers_df["name"], suppliers_df["id"]))
                sup_id = supplier_map.get(row["supplier"], 1)
                products_df = get_all_products()
                pid = products_df[products_df["sku"] == row["sku"]]["id"].values[0]
                if st.button(f"📦 Create PO", key=f"po_{row['sku']}"):
                    create_purchase_order(pid, sup_id, int(row["reorder_qty"]))
                    st.success(f"Purchase Order created for {row['name']}!")
                    st.rerun()
            st.progress(min(pct, 100) / 100)
            st.markdown("---")

# ════════════════════════════════════════════════════════════
# PAGE 5: PURCHASE ORDERS
# ════════════════════════════════════════════════════════════
elif page_name == "Purchase Orders":
    render_page_title("📋 Purchase Orders", "Track supplier orders and update delivery status")

    col1, col2 = st.columns([1.4, 1])

    with col1:
        orders_df = get_purchase_orders()
        if not orders_df.empty:
            status_colors = {"Delivered": "#e8f8f0", "Pending": "#fef9e7", "In Transit": "#e8f0fe", "Cancelled": "#fde8e8"}

            for _, row in orders_df.iterrows():
                bg = status_colors.get(row["status"], "#f5f5f5")
                st.markdown(f"""
                <div class='po-card' style='background:{bg};'>
                    <strong>PO #{row['id']}</strong> — {row['product']} <span class='po-meta'>({row['category']})</span><br>
                    <span class='po-meta'>Supplier: <b>{row['supplier']}</b> | Qty: <b>{row['quantity']}</b> units | Expected: <b>{row['expected_at']}</b></span>
                </div>
                """, unsafe_allow_html=True)

                if row["status"] not in ["Delivered", "Cancelled"]:
                    new_status = st.selectbox(f"Update PO #{row['id']} status",
                                              ["Pending", "In Transit", "Delivered", "Cancelled"],
                                              index=["Pending", "In Transit", "Delivered", "Cancelled"].index(row["status"]),
                                              key=f"status_{row['id']}")
                    if new_status != row["status"]:
                        if st.button(f"Update → {new_status}", key=f"upd_{row['id']}"):
                            update_order_status(row["id"], new_status)
                            st.success(f"PO #{row['id']} updated to {new_status}")
                            st.rerun()

    with col2:
        st.markdown("### ➕ New Purchase Order")
        products_df = get_all_products()
        suppliers_df = get_suppliers()
        product_opts = dict(zip(products_df["name"], products_df["id"]))
        supplier_opts = dict(zip(suppliers_df["name"], suppliers_df["id"]))
        sel_prod = st.selectbox("Product", list(product_opts.keys()), key="po_prod")
        sel_sup = st.selectbox("Supplier", list(supplier_opts.keys()), key="po_sup")
        po_qty = st.number_input("Order Quantity", min_value=1, value=50, key="po_qty")
        po_days = st.number_input("Expected delivery (days)", min_value=1, value=7, key="po_days")
        if st.button("📦 Place Order", use_container_width=True):
            create_purchase_order(product_opts[sel_prod], supplier_opts[sel_sup], po_qty, po_days)
            st.success(f"✅ Purchase Order placed for {sel_prod}")
            st.rerun()

# ════════════════════════════════════════════════════════════
# PAGE 6: ADD PRODUCT
# ════════════════════════════════════════════════════════════
elif page_name == "Add Product":
    render_page_title("➕ Add New Product", "Register a new SKU into the inventory system")

    with st.form("add_product_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Product Name *", placeholder="e.g. Pressure Cooker 12L")
            category = st.selectbox("Category", ["Pressure Cookers", "Cookware", "Accessories", "Spare Parts"])
            sku = st.text_input("SKU Code *", placeholder="e.g. PC-12L-016")
            unit_price = st.number_input("Unit Price (₹)", min_value=1.0, value=999.0)
        with col2:
            reorder_level = st.number_input("Reorder Level (units)", min_value=1, value=20)
            reorder_qty = st.number_input("Reorder Quantity", min_value=1, value=40)
            suppliers_df = get_suppliers()
            supplier_opts = dict(zip(suppliers_df["name"], suppliers_df["id"]))
            supplier = st.selectbox("Supplier", list(supplier_opts.keys()))
            initial_stock = st.number_input("Initial Stock", min_value=0, value=50)

        submitted = st.form_submit_button("✅ Add Product", use_container_width=True)
        if submitted:
            if not name or not sku:
                st.error("Product name and SKU are required.")
            else:
                try:
                    add_product(name, category, sku, unit_price, reorder_level,
                                reorder_qty, supplier_opts[supplier], initial_stock)
                    st.success(f"✅ Product '{name}' added successfully with SKU {sku}!")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# ════════════════════════════════════════════════════════════
# PAGE 7: ANALYTICS
# ════════════════════════════════════════════════════════════
elif page_name == "Analytics":
    render_page_title("📈 Analytics & Insights", "Deep-dive into inventory patterns and supply chain performance")

    products_df = get_all_products().copy()
    movements_df = get_stock_movements(90).copy()
    cat_df = get_category_stock().copy()

    if products_df.empty:
        st.info("No product data is available yet. Add products to unlock analytics.")
    else:
        products_df["total_value"] = products_df["current_stock"] * products_df["unit_price"]
        total_inventory = products_df["total_value"].sum()
        avg_unit_price = products_df["unit_price"].mean()
        stock_turn_candidates = movements_df[movements_df["movement_type"] == "OUT"]["quantity"].sum() if not movements_df.empty else 0

        k1, k2, k3 = st.columns(3)
        with k1:
            st.metric("💰 Total Inventory Value", f"₹{total_inventory:,.0f}")
        with k2:
            st.metric("📦 Avg Unit Price", f"₹{avg_unit_price:,.0f}")
        with k3:
            st.metric("🚚 Units Dispatched (90d)", int(stock_turn_candidates))

        tab1, tab2, tab3 = st.tabs(["📊 Stock Analysis", "🔄 Movement Analysis", "💰 Value Analysis"])

        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                fig = px.bar(
                    products_df.sort_values("current_stock"),
                    x="current_stock",
                    y="name",
                    orientation="h",
                    color="category",
                    title="Stock Level — All Products",
                    color_discrete_sequence=px.colors.qualitative.Set2,
                )
                apply_chart_theme(fig, 500, xaxis_title="Units in Stock", yaxis_title="")
                st.plotly_chart(fig, use_container_width=True)
            with col2:
                fig2 = px.scatter(
                    products_df,
                    x="current_stock",
                    y="unit_price",
                    size="reorder_level",
                    color="category",
                    hover_name="name",
                    title="Stock vs Unit Price",
                    color_discrete_sequence=px.colors.qualitative.Set2,
                )
                apply_chart_theme(fig2, 500, xaxis_title="Current Stock", yaxis_title="Unit Price")
                st.plotly_chart(fig2, use_container_width=True)

        with tab2:
            if movements_df.empty:
                st.info("No stock movement records are available for the last 90 days.")
            else:
                movements_df["date"] = pd.to_datetime(movements_df["moved_at"])
                daily = movements_df.groupby(
                    [movements_df["date"].dt.date, "movement_type"]
                )["quantity"].sum().reset_index()
                daily.columns = ["date", "type", "quantity"]

                fig3 = px.area(
                    daily,
                    x="date",
                    y="quantity",
                    color="type",
                    title="Daily Stock Movement (Last 90 Days)",
                    color_discrete_map={"IN": "#27ae60", "OUT": "#e74c3c"},
                )
                apply_chart_theme(fig3, 300, xaxis_title="Date", yaxis_title="Quantity")
                st.plotly_chart(fig3, use_container_width=True)

                col1, col2 = st.columns(2)
                with col1:
                    cat_move = movements_df.groupby(["category", "movement_type"])["quantity"].sum().reset_index()
                    fig4 = px.bar(
                        cat_move,
                        x="category",
                        y="quantity",
                        color="movement_type",
                        barmode="group",
                        title="Movement by Category",
                        color_discrete_map={"IN": "#27ae60", "OUT": "#e74c3c"},
                    )
                    apply_chart_theme(fig4, 300, xaxis_title="Category", yaxis_title="Quantity")
                    st.plotly_chart(fig4, use_container_width=True)
                with col2:
                    top_moved = (
                        movements_df[movements_df["movement_type"] == "OUT"]
                        .groupby("product_name")["quantity"]
                        .sum()
                        .nlargest(8)
                        .reset_index()
                    )
                    if top_moved.empty:
                        st.info("No outbound dispatches recorded yet.")
                    else:
                        fig5 = px.bar(
                            top_moved,
                            x="quantity",
                            y="product_name",
                            orientation="h",
                            title="Top 8 Most Dispatched Products",
                            color="quantity",
                            color_continuous_scale="Reds",
                        )
                        apply_chart_theme(fig5, 300, xaxis_title="Quantity", yaxis_title="")
                        st.plotly_chart(fig5, use_container_width=True)

        with tab3:
            col1, col2 = st.columns(2)
            with col1:
                if cat_df.empty:
                    st.info("Category-level value data is not available yet.")
                else:
                    fig6 = px.pie(
                        cat_df,
                        values="total_value",
                        names="category",
                        hole=0.55,
                        title="Inventory Value Share by Category",
                        color_discrete_sequence=["#0f3460", "#e94560", "#27ae60", "#f39c12", "#2980b9"],
                    )
                    apply_chart_theme(fig6, 400)
                    st.plotly_chart(fig6, use_container_width=True)
            with col2:
                top_val = products_df.nlargest(8, "total_value")[["name", "total_value", "category"]]
                fig7 = px.bar(
                    top_val,
                    x="total_value",
                    y="name",
                    orientation="h",
                    color="category",
                    title="Top 8 Products by Inventory Value",
                    color_discrete_sequence=px.colors.qualitative.Set2,
                )
                apply_chart_theme(fig7, 400, xaxis_title="Inventory Value", yaxis_title="")
                fig7.update_xaxes(tickprefix="₹")
                st.plotly_chart(fig7, use_container_width=True)
