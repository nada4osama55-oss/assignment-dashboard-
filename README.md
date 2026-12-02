# Superstore Executive BI Dashboard (BIDM – Assignment 3)

- **Live App:** https://knyu2jrpopzhydpwwl2per.streamlit.app/
- **Dataset:** Sample - Superstore (`data/Sample - Superstore.csv`)

## Overview
An interactive Business Intelligence dashboard built with Python, Streamlit, and Plotly to explore regional, category, and segment performance alongside sales and profit trends.

## Key Features
- **OLAP Filtering:** Sidebar filters for **Region**, **Category**, and **Segment** with empty-selection protection.
- **KPI Summary:** Cards tracking **Total Sales**, **Total Profit & Margin %**, **Orders Shown**, and **Average Discount**.
- **Interactive Visualizations:** Monthly sales trend, sales by category colored by profit, and a sales-vs.-profit scatter chart.
- **Data Access:** Automated insight banner, filtered record preview, and CSV export.

## Business Recommendations
1. **Tighten discount rules on low-margin orders:** Audit orders with steep discounts where profit drops or turns negative, and set discount caps on vulnerable categories or regions.
2. **Focus inventory and campaigns on peak periods:** Align stock levels and promotions with top-performing categories and segments during high-demand months.
3. **Investigate high-sales, low-profit orders:** Drill into orders with strong revenue but weak or negative profit to check whether shipping modes or regional fulfillment costs are eroding margins.