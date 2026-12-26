import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analyzer import CustomerAnalyticsEngine
from src.data_generator import CustomerTransactionGenerator

# ---------------------------------------------------------
# 1. Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Kyrillos Maurice | E-Commerce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# 2. Custom Dark-Theme CSS (Cards, Sidebar & Live Badge)
# ---------------------------------------------------------
st.markdown("""
<style>
    .stApp {
        background-color: #070b14;
    }
    section[data-testid="stSidebar"] {
        background-color: #0b1120;
        border-right: 1px solid #1e293b;
    }
    .kpi-card {
        background: linear-gradient(145deg, #0f172a, #111827);
        border: 1px solid #1e293b;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
    }
    .kpi-title {
        color: #94a3b8;
        font-size: 13px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        margin-bottom: 6px;
    }
    .kpi-value {
        color: #f8fafc;
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .kpi-delta {
        color: #34d399;
        font-size: 12px;
        font-weight: 600;
    }
    .live-badge {
        display: inline-block;
        background-color: rgba(16, 185, 129, 0.15);
        color: #34d399;
        border: 1px solid #10b981;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 3. Cached Data Loading & Analytics Pipeline
# ---------------------------------------------------------
@st.cache_data
def load_and_analyze_data():
    data_path = "data/ecommerce_transactions.csv"
    # Auto-generate dataset if not present (e.g., on cloud deployment)
    try:
        engine = CustomerAnalyticsEngine(data_path)
    except FileNotFoundError:
        CustomerTransactionGenerator(n_customers=500, n_orders=3500, seed=42).generate_and_save(data_path)
        engine = CustomerAnalyticsEngine(data_path)

    retention = engine.compute_cohort_retention()
    rfm = engine.compute_rfm()
    stats_res = engine.run_statistical_tests()
    return engine.df, retention, rfm, stats_res


df, retention_matrix, rfm_df, stats_results = load_and_analyze_data()

# ---------------------------------------------------------
# 4. Sidebar: Brand Logo, Navigation & Interactive Filters
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:12px; padding:10px 4px 20px 4px; border-bottom:1px solid #1e293b;">
        <div style="width:40px; height:40px; border-radius:10px; background:linear-gradient(135deg, #06b6d4, #6366f1);
                    display:flex; align-items:center; justify-content:center; font-weight:800; color:white; font-size:18px;">
            KM
        </div>
        <div>
            <div style="color:#f8fafc; font-weight:700; font-size:16px; letter-spacing:0.5px;">KYRILLOS MAURICE</div>
            <div style="color:#38bdf8; font-size:11px; font-weight:600;">ANALYTICS STUDIO</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Navigation")
    page = st.radio(
        "Select View",
        ["Overview", "Customer RFM & Cohort", "Statistical Insights", "Data Explorer"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### Interactive Filters")

    # Date range filter formatted in ISO English (YYYY-MM-DD)
    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()
    date_range = st.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        format="YYYY-MM-DD"
    )

    # Category multiselect filter
    all_categories = sorted(df["category"].unique())
    selected_categories = st.multiselect("Category", options=all_categories, default=all_categories)

    # Region multiselect filter
    all_regions = sorted(df["region"].unique())
    selected_regions = st.multiselect("Region", options=all_regions, default=all_regions)

    # Payment method multiselect filter
    all_payments = sorted(df["payment_method"].unique())
    selected_payments = st.multiselect("Payment Method", options=all_payments, default=all_payments)

# Apply selected sidebar filters to dataset
if len(date_range) == 2:
    start_d, end_d = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start_d, end_d = pd.to_datetime(min_date), pd.to_datetime(max_date)

filtered_df = df[
    (df["order_date"] >= start_d) &
    (df["order_date"] <= end_d) &
    (df["category"].isin(selected_categories)) &
    (df["region"].isin(selected_regions)) &
    (df["payment_method"].isin(selected_payments))
]

# ---------------------------------------------------------
# 5. Top Header & Excel Export Button
# ---------------------------------------------------------
head_col1, head_col2 = st.columns([4, 1])
with head_col1:
    st.markdown(
        "<h2 style='margin-bottom:0;'>E-Commerce Executive Dashboard <span class='live-badge'>● LIVE</span></h2>",
        unsafe_allow_html=True
    )
    st.caption(f"Showing {len(filtered_df):,} filtered orders out of {len(df):,} total records")

with head_col2:
    # Export filtered DataFrame to an in-memory Excel workbook
    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        filtered_df.to_excel(writer, index=False, sheet_name="Filtered_Sales")
    st.download_button(
        label="📥 Export Excel",
        data=excel_buffer.getvalue(),
        file_name="kyrillos_ecommerce_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------
# 6. Page Views
# ---------------------------------------------------------
if filtered_df.empty:
    st.warning("No data matches your current filters. Please adjust the sidebar filters.")

elif page == "Overview":
    # Compute filtered KPI metrics
    total_rev = filtered_df["net_revenue"].sum()
    total_orders = len(filtered_df)
    unique_cust = filtered_df["customer_id"].nunique()
    aov = filtered_df["net_revenue"].mean()

    # Render 4 KPI cards
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f"<div class='kpi-card'><div class='kpi-title'>Total Net Revenue</div><div class='kpi-value'>${total_rev:,.0f}</div><div class='kpi-delta'>▲ Filtered Period</div></div>", unsafe_allow_html=True)
    k2.markdown(f"<div class='kpi-card'><div class='kpi-title'>Total Orders</div><div class='kpi-value'>{total_orders:,}</div><div class='kpi-delta'>● Verified Transactions</div></div>", unsafe_allow_html=True)
    k3.markdown(f"<div class='kpi-card'><div class='kpi-title'>Active Customers</div><div class='kpi-value'>{unique_cust:,}</div><div class='kpi-delta'>▲ Unique Buyers</div></div>", unsafe_allow_html=True)
    k4.markdown(f"<div class='kpi-card'><div class='kpi-title'>Avg Order Value</div><div class='kpi-value'>${aov:,.2f}</div><div class='kpi-delta'>● Net After Discount</div></div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Row 1: Monthly Revenue Area Chart + Category Donut Chart
    c1, c2 = st.columns([2, 1])
    with c1:
        monthly = (
            filtered_df.assign(month=filtered_df["order_date"].dt.to_period("M").astype(str))
            .groupby("month", as_index=False)["net_revenue"].sum()
        )
        fig_area = px.area(
            monthly, x="month", y="net_revenue", markers=True,
            title="Monthly Net Revenue Trend", template="plotly_dark"
        )
        fig_area.update_traces(line=dict(color="#38bdf8", width=3), fillcolor="rgba(56, 189, 248, 0.18)")
        fig_area.update_layout(paper_bgcolor="#0f172a", plot_bgcolor="#0f172a", margin=dict(l=20, r=20, t=45, b=20))
        st.plotly_chart(fig_area, use_container_width=True)

    with c2:
        cat_rev = filtered_df.groupby("category", as_index=False)["net_revenue"].sum()
        fig_donut = px.pie(
            cat_rev, names="category", values="net_revenue", hole=0.58,
            title="Revenue Share by Category", template="plotly_dark",
            color_discrete_sequence=["#38bdf8", "#818cf8", "#34d399", "#a78bfa", "#f472b6"]
        )
        fig_donut.update_layout(paper_bgcolor="#0f172a", margin=dict(l=10, r=10, t=45, b=10))
        st.plotly_chart(fig_donut, use_container_width=True)

    # Row 2: Revenue by Region + Revenue by Payment Method
    c3, c4 = st.columns(2)
    with c3:
        reg_rev = filtered_df.groupby("region", as_index=False)["net_revenue"].sum().sort_values("net_revenue", ascending=False)
        fig_bar = px.bar(
            reg_rev, x="region", y="net_revenue", color="net_revenue",
            color_continuous_scale="Blues", title="Revenue by Region", template="plotly_dark"
        )
        fig_bar.update_layout(paper_bgcolor="#0f172a", plot_bgcolor="#0f172a", showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with c4:
        pay_rev = filtered_df.groupby("payment_method", as_index=False)["net_revenue"].sum().sort_values("net_revenue")
        fig_hbar = px.bar(
            pay_rev, x="net_revenue", y="payment_method", orientation="h",
            title="Revenue by Payment Method", template="plotly_dark",
            color_discrete_sequence=["#34d399"]
        )
        fig_hbar.update_layout(paper_bgcolor="#0f172a", plot_bgcolor="#0f172a")
        st.plotly_chart(fig_hbar, use_container_width=True)

elif page == "Customer RFM & Cohort":
    st.subheader("RFM Customer Segmentation & Cohort Retention")
    col_a, col_b = st.columns(2)
    with col_a:
        summary = rfm_df.groupby("segment", as_index=False).agg(
            customers=("customer_id", "count"),
            avg_spend=("monetary", "mean")
        ).round(2)
        fig_tree = px.treemap(
            summary, path=["segment"], values="customers", color="avg_spend",
            color_continuous_scale="Viridis", title="RFM Segments (Size = Customers)", template="plotly_dark"
        )
        fig_tree.update_layout(paper_bgcolor="#0f172a")
        st.plotly_chart(fig_tree, use_container_width=True)

    with col_b:
        fig_heat = px.imshow(
            retention_matrix, text_auto=".1f", color_continuous_scale="Teal",
            title="Monthly Cohort Retention Rate (%)", template="plotly_dark"
        )
        fig_heat.update_layout(paper_bgcolor="#0f172a")
        st.plotly_chart(fig_heat, use_container_width=True)

elif page == "Statistical Insights":
    st.subheader("SciPy Hypothesis Testing Results (alpha = 0.05)")
    s1, s2 = st.columns(2)
    anova = stats_results["category_anova"]
    ttest = stats_results["q4_peak_ttest"]

    s1.info(f"**1. Category ANOVA Test**\n\n- F-Statistic: `{anova['f_statistic']}`\n- p-value: `{anova['p_value']:.4e}`\n- Result: **{anova['interpretation']}**")
    s2.info(f"**2. Q4 Peak Season T-Test**\n\n- t-Statistic: `{ttest['t_statistic']}`\n- p-value: `{ttest['p_value']:.4e}`\n- Q4 Mean: `${ttest['q4_mean']}` vs Non-Q4: `${ttest['non_q4_mean']}`")

    fig_box = px.box(
        filtered_df, x="category", y="net_revenue", color="category",
        title="Order Value Distribution by Category", template="plotly_dark"
    )
    fig_box.update_layout(paper_bgcolor="#0f172a", plot_bgcolor="#0f172a", showlegend=False)
    st.plotly_chart(fig_box, use_container_width=True)

elif page == "Data Explorer":
    st.subheader("Filtered Transactions Table")
    st.dataframe(filtered_df.sort_values("order_date", ascending=False), use_container_width=True, height=500)