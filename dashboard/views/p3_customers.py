"""Page 3: Customer Analytics (Pink #DB2777)."""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from components import (
    render_chart,
    render_download_csv,
    render_empty_state,
    render_page_header,
)
from config import CITY_COLORS, PAGE_MAP
from data_loader import apply_filters

META = PAGE_MAP["customers"]
ACCENT = META["accent"]

DEFS = {
    "Active Customer": "Registered customer with at least 1 delivered order in the filtered selection.",
    "One-Time vs Repeat": "One-Time = exactly 1 order; Repeat = 2 or more orders.",
    "Tenure": "Days between signup_date and 2026-11-22 (latest order date).",
    "Signup-to-First-Order Gap": "Note: 99.7% of customers signed up before 2026-08-03 (when orders data starts), so observed gaps are left-censored.",
}


def render(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict, filters: dict) -> None:
    render_page_header(META, filters, DEFS)
    d = apply_filters(delivered, filters, include_status=False)
    if d.empty:
        render_empty_state("cust")
        return

    customers = dims["customers"].copy()
    if filters["global_city"]:
        customers = customers[customers["city"].isin(filters["global_city"])]

    latest_dt = delivered["order_date"].max()
    c_agg = d.groupby("customer_id", as_index=False).agg(
        orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        first_order_date=("order_date", "min"),
        night_orders=("is_night", "sum"),
    )
    cust = customers.merge(c_agg, on="customer_id", how="inner")
    cust["customer_type"] = np.where(cust["orders"] == 1, "One-Time (1 order)", "Repeat (2+ orders)")
    cust["tenure_days"] = (latest_dt - cust["signup_date"]).dt.days
    cust["signup_gap_days"] = (cust["first_order_date"] - cust["signup_date"]).dt.days

    tab_charts, tab_table = st.tabs(["Charts", "Table"])
    with tab_charts:
        # Row 1: City distribution bar + New/One-time vs Repeat donut
        c1, c2 = st.columns([1.2, 1])
        with c1:
            cc = cust.groupby("city", as_index=False).size().rename(columns={"size": "customers"}).sort_values("customers", ascending=False)
            fig_cc = px.bar(
                cc, x="city", y="customers", color="city", color_discrete_map=CITY_COLORS,
                text="customers", title="Active Customers by City",
            )
            fig_cc.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig_cc.update_layout(showlegend=False, xaxis_title="", yaxis_title="Unique Customers", yaxis_range=[0, cc["customers"].max() * 1.18])
            render_chart(fig_cc, ACCENT, 340)
        with c2:
            rt = cust["customer_type"].value_counts().reset_index()
            rt.columns = ["type", "customers"]
            fig_rt = px.pie(
                rt, names="type", values="customers", hole=0.58,
                color="type", color_discrete_map={"Repeat (2+ orders)": ACCENT, "One-Time (1 order)": "#94A3B8"},
                title="One-Time vs Repeat Customers",
            )
            fig_rt.update_traces(textinfo="percent+label", hovertemplate="%{label}: %{value:,} (%{percent})<extra></extra>")
            render_chart(fig_rt, ACCENT, 340)

        # Row 2: Order frequency histogram + Lifetime activity scatter
        c3, c4 = st.columns(2)
        with c3:
            freq = cust.copy()
            freq["orders_capped"] = freq["orders"].clip(upper=20)
            fig_fr = px.histogram(
                freq, x="orders_capped", nbins=20, color_discrete_sequence=[ACCENT],
                title="Order Frequency Distribution (Capped at 20+)",
            )
            fig_fr.update_layout(xaxis_title="Orders per Customer", yaxis_title="Customers", bargap=0.1)
            render_chart(fig_fr, ACCENT, 340)
        with c4:
            samp = cust.sample(min(2500, len(cust)), random_state=42)
            fig_sc = px.scatter(
                samp, x="orders", y="gross_gmv", color="city", color_discrete_map=CITY_COLORS,
                opacity=0.55, title=f"Customer Activity: Orders vs GMV (sample n={len(samp):,})",
                hover_data=["customer_id", "tenure_days"],
            )
            fig_sc.update_layout(xaxis_title="Delivered Orders", yaxis_title="Total Gross GMV (₹)")
            render_chart(fig_sc, ACCENT, 340)

        # Row 3: Tenure histogram + Signup-to-first-order gap histogram
        c5, c6 = st.columns(2)
        with c5:
            fig_tn = px.histogram(
                cust, x="tenure_days", nbins=24, color_discrete_sequence=["#BE185D"],
                title="Customer Tenure Distribution (Days since Signup)",
            )
            fig_tn.update_layout(xaxis_title="Tenure (days)", yaxis_title="Customers", bargap=0.06)
            render_chart(fig_tn, ACCENT, 340)
        with c6:
            fig_gap = px.histogram(
                cust, x="signup_gap_days", nbins=24, color_discrete_sequence=["#9D174D"],
                title="Observed Signup → First Order Gap (Days)*",
            )
            fig_gap.update_layout(xaxis_title="Days from Signup to First Observed Order", yaxis_title="Customers", bargap=0.06)
            render_chart(fig_gap, ACCENT, 340)
            st.caption("*Orders data begins 2026-08-03; 99.7% of customers signed up earlier, so true first orders occurred before the window.")

    with tab_table:
        tbl = cust.sort_values("gross_gmv", ascending=False).head(500).copy()
        tbl["gross_gmv"] = tbl["gross_gmv"].round(2)
        st.caption("Showing top 500 customers by GMV for current filters.")
        st.dataframe(tbl[["customer_id", "city", "signup_date", "tenure_days", "orders", "night_orders", "gross_gmv", "customer_type"]], width="stretch", hide_index=True)
        render_download_csv(tbl, "customer_analytics_top500.csv", "cust_download_csv")
