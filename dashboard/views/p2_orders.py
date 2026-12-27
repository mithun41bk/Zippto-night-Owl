"""Page 2: Order Analytics (Violet #7C3AED)."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from components import (
    render_chart,
    render_download_csv,
    render_empty_state,
    render_page_header,
)
from config import CITY_COLORS, PAGE_MAP, SEMANTIC
from data_loader import apply_filters

META = PAGE_MAP["orders"]
ACCENT = META["accent"]

DEFS = {
    "Delivered Orders": "Valid non-test delivered orders (refunds linked, not new orders).",
    "GMV": "Gross Merchandise Value (INR) before refunds.",
    "AOV": "Average Order Value = Gross GMV ÷ Delivered Orders.",
    "Night / Day": "Night is 00:00–03:59 IST; Day is 04:00–23:59 IST (04–05 closed).",
    "Promo Code": "Missing promo codes are labeled NO_PROMO.",
}


def render(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict, filters: dict) -> None:
    render_page_header(META, filters, DEFS)
    d = apply_filters(delivered, filters, include_status=False)
    if filters["global_status"] == "Refunded":
        d = d[d["is_refunded"]]
    elif filters["global_status"] == "Cancelled":
        st.info("Cancelled orders have no delivered GMV or AOV metrics. Showing valid order counts instead.")
        m = apply_filters(merged, filters, include_status=True)
        if m.empty:
            render_empty_state("orders")
            return
        st.dataframe(m.groupby(["city", "period"], as_index=False).size().rename(columns={"size": "cancelled_orders"}), width="stretch", hide_index=True)
        return

    if d.empty:
        render_empty_state("orders")
        return

    grain = st.segmented_control(
        "Trend granularity",
        options=["Daily", "Weekly"],
        default="Weekly",
        key="orders_trend_grain",
    ) or "Weekly"

    tab_charts, tab_table = st.tabs(["Charts", "Table"])
    with tab_charts:
        # Row 1: City orders bar + Day vs Night donut
        c1, c2 = st.columns([1.25, 1])
        with c1:
            co = d.groupby("city", as_index=False).size().rename(columns={"size": "orders"}).sort_values("orders", ascending=False)
            fig_co = px.bar(
                co, x="city", y="orders", color="city", color_discrete_map=CITY_COLORS,
                text="orders", title="Delivered Orders by City",
            )
            fig_co.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig_co.update_layout(showlegend=False, xaxis_title="", yaxis_title="Orders", yaxis_range=[0, co["orders"].max() * 1.18])
            render_chart(fig_co, ACCENT, 340)
        with c2:
            dn = d.groupby("period", as_index=False).size().rename(columns={"size": "orders"})
            fig_dn = px.pie(
                dn, names="period", values="orders", hole=0.58,
                color="period", color_discrete_map={"Day": SEMANTIC["Day"], "Night": SEMANTIC["Night"]},
                title="Day vs Night Order Share",
            )
            fig_dn.update_traces(textinfo="percent+label", hovertemplate="%{label}: %{value:,} (%{percent})<extra></extra>")
            render_chart(fig_dn, ACCENT, 340)

        # Row 2: Daily/Weekly trend line + Hour × Weekday heatmap
        c3, c4 = st.columns(2)
        with c3:
            if grain == "Daily":
                tr = d.groupby(["order_date", "period"], as_index=False).size().rename(columns={"order_date": "x_val", "size": "orders"})
                x_lbl, title_tr = "Date (IST)", "Daily Order Trend (Day vs Night)"
            else:
                tr = d.groupby(["week_num", "period"], as_index=False).size().rename(columns={"week_num": "x_val", "size": "orders"})
                x_lbl, title_tr = "Project Week", "Weekly Order Trend (Day vs Night)"
            fig_tr = px.line(
                tr, x="x_val", y="orders", color="period", markers=(grain == "Weekly"),
                color_discrete_map={"Day": SEMANTIC["Day"], "Night": SEMANTIC["Night"]},
                title=title_tr,
            )
            fig_tr.update_layout(xaxis_title=x_lbl, yaxis_title="Orders")
            render_chart(fig_tr, ACCENT, 350)
        with c4:
            dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            piv = d.pivot_table(index="day_of_week", columns="hour_ist", values="order_id", aggfunc="count", fill_value=0)
            piv = piv.reindex([x for x in dow_order if x in piv.index])
            piv = piv.reindex(columns=range(24), fill_value=0)
            fig_hm = px.imshow(
                piv, color_continuous_scale="Purples", aspect="auto",
                labels=dict(x="Hour of Day (IST)", y="Day of Week", color="Orders"),
                title="Order Demand Heatmap (Hour × Weekday)",
            )
            fig_hm.update_xaxes(dtick=2)
            render_chart(fig_hm, ACCENT, 350)

        # Row 3: City GMV & AOV bars + Promo horizontal bar
        c5, c6 = st.columns(2)
        with c5:
            ca = d.groupby("city", as_index=False).agg(gmv=("gmv", "sum"), aov=("gmv", "mean")).sort_values("gmv", ascending=False)
            fig_ca = go.Figure()
            fig_ca.add_trace(go.Bar(name="Gross GMV (₹ L)", x=ca["city"], y=ca["gmv"] / 1e5, marker_color=ACCENT, yaxis="y"))
            fig_ca.add_trace(go.Scatter(name="AOV (₹)", x=ca["city"], y=ca["aov"], mode="lines+markers+text", marker=dict(size=9, color="#0D9488"), line=dict(width=2.5, color="#0D9488"), text=[f"₹{v:.0f}" for v in ca["aov"]], textposition="top center", yaxis="y2"))
            fig_ca.update_layout(
                title="City GMV (Bars) and AOV (Line)",
                yaxis=dict(title="Gross GMV (₹ Lakhs)", gridcolor="#E2E8F0"),
                yaxis2=dict(title="AOV (₹)", overlaying="y", side="right", range=[0, ca["aov"].max() * 1.35], showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            render_chart(fig_ca, ACCENT, 350)
        with c6:
            pr = d.groupby("promo_clean", as_index=False).size().rename(columns={"size": "orders"}).sort_values("orders", ascending=True)
            fig_pr = go.Figure(
                go.Bar(
                    y=pr["promo_clean"], x=pr["orders"], orientation="h",
                    marker_color=[SEMANTIC.get(p, ACCENT) for p in pr["promo_clean"]],
                    text=[f"{v:,} ({v/len(d)*100:.1f}%)" for v in pr["orders"]],
                    textposition="outside",
                )
            )
            fig_pr.update_layout(title="Orders by Promotional Code", xaxis_title="Orders", yaxis_title="", xaxis_range=[0, pr["orders"].max() * 1.28])
            render_chart(fig_pr, ACCENT, 350)

    with tab_table:
        tbl = d.groupby(["city", "period", "promo_clean"], as_index=False).agg(
            orders=("order_id", "count"),
            gross_gmv=("gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            aov=("gmv", "mean"),
            avg_discount=("discount", "mean"),
        ).round(2)
        st.dataframe(tbl, width="stretch", hide_index=True)
        render_download_csv(tbl, "order_analytics.csv", "orders_download_csv")
