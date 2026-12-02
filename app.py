from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

# Page setup
st.set_page_config(page_title="Superstore Executive BI Dashboard", layout="wide")


# Load and clean the CSV once, then cache it so filters stay fast
@st.cache_data
def load_data() -> pd.DataFrame:
    csv_path = Path(__file__).parent / "data" / "Sample - Superstore.csv"

    # Some Superstore CSV files use latin-1 encoding instead of utf-8
    try:
        df = pd.read_csv(csv_path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(csv_path, encoding="latin-1")

    # Clean extra spaces in column names just in case
    df.columns = [col.strip() for col in df.columns]

    # Convert Order Date to a real date and create a Year-Month label for trends
    if "Order Date" in df.columns:
        df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
        df = df.dropna(subset=["Order Date"])
        df["YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)

    # Make sure numeric columns are numbers
    for num_col in ["Sales", "Profit", "Quantity", "Discount"]:
        if num_col in df.columns:
            df[num_col] = pd.to_numeric(df[num_col], errors="coerce").fillna(0)

    return df


df = load_data()

st.title("🛒 Superstore Executive BI Dashboard")
st.caption("Interactive OLAP slicing, KPI tracking, and visual analytics for Assignment 3")

# --- SIDEBAR FILTERS (3 filters: Region, Category, Segment) ---
st.sidebar.header("🔎 OLAP Filters")

regions = sorted(df["Region"].dropna().unique())
categories = sorted(df["Category"].dropna().unique())
segments = sorted(df["Segment"].dropna().unique())

selected_regions = st.sidebar.multiselect("Region", options=regions, default=regions)
selected_categories = st.sidebar.multiselect("Category", options=categories, default=categories)
selected_segments = st.sidebar.multiselect("Segment", options=segments, default=segments)

# Filter the table based on user selections (OLAP Slice & Dice)
filtered = df[
    df["Region"].isin(selected_regions)
    & df["Category"].isin(selected_categories)
    & df["Segment"].isin(selected_segments)
]

# Guard against empty selection so the app never crashes
if filtered.empty:
    st.warning("⚠️ No orders match your current filters. Select at least one option in each filter.")
    st.stop()

# --- KPI CARDS ---
total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
profit_margin = (total_profit / total_sales * 100) if total_sales else 0.0
total_orders = len(filtered)
avg_discount = filtered["Discount"].mean() * 100 if "Discount" in filtered.columns else 0.0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales", f"${total_sales:,.0f}")
k2.metric("Total Profit", f"${total_profit:,.0f}", f"{profit_margin:.1f}% margin")
k3.metric("Orders Shown", f"{total_orders:,}")
k4.metric("Avg Discount", f"{avg_discount:.1f}%")

# --- AUTOMATED BUSINESS INSIGHT ---
by_cat = filtered.groupby("Category", as_index=False)[["Sales", "Profit"]].sum()
top_sales_cat = by_cat.sort_values("Sales", ascending=False).iloc[0]["Category"]

by_reg = filtered.groupby("Region", as_index=False)[["Sales", "Profit"]].sum()
by_reg["Margin_%"] = by_reg.apply(
    lambda r: (r["Profit"] / r["Sales"] * 100) if r["Sales"] else 0.0, axis=1
)
lowest_margin_row = by_reg.sort_values("Margin_%", ascending=True).iloc[0]

if lowest_margin_row["Margin_%"] < 10.0:
    st.warning(
        f"💡 **Insight:** **{top_sales_cat}** brings in the highest sales, while "
        f"**{lowest_margin_row['Region']}** has the lowest profit margin at "
        f"**{lowest_margin_row['Margin_%']:.1f}%**—check heavy discounting or shipping costs there."
    )
else:
    st.info(
        f"💡 **Insight:** **{top_sales_cat}** leads sales in this view, and "
        f"**{lowest_margin_row['Region']}** has the lowest margin at "
        f"**{lowest_margin_row['Margin_%']:.1f}%**."
    )

# --- INTERACTIVE PLOTLY CHARTS (3 visuals) ---
col_left, col_right = st.columns(2)

with col_left:
    if "YearMonth" in filtered.columns:
        monthly_sales = (
            filtered.groupby("YearMonth", as_index=False)["Sales"]
            .sum()
            .sort_values("YearMonth")
        )
        fig_trend = px.line(
            monthly_sales,
            x="YearMonth",
            y="Sales",
            markers=True,
            title="📈 Monthly Sales Trend",
            template="plotly_dark",
        )
        st.plotly_chart(fig_trend, use_container_width=True)

with col_right:
    cat_ranked = by_cat.sort_values("Sales", ascending=True)
    fig_bar = px.bar(
        cat_ranked,
        x="Sales",
        y="Category",
        orientation="h",
        color="Profit",
        title="📊 Sales by Category (Colored by Profit)",
        template="plotly_dark",
    )
    st.plotly_chart(fig_bar, use_container_width=True)

if {"Sales", "Profit"}.issubset(filtered.columns):
    fig_scatter = px.scatter(
        filtered,
        x="Sales",
        y="Profit",
        color="Category",
        size="Quantity" if "Quantity" in filtered.columns else None,
        hover_data=["Region", "Segment", "Discount"] if "Discount" in filtered.columns else ["Region", "Segment"],
        title="🎯 Sales vs. Profit by Category",
        template="plotly_dark",
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# --- DATA PREVIEW + CSV DOWNLOAD ---
st.subheader("📄 Filtered Records")
st.dataframe(filtered.head(100), use_container_width=True, hide_index=True)

st.download_button(
    label="⬇️ Download Filtered Data as CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_superstore.csv",
    mime="text/csv",
)