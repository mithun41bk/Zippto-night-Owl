"""Page 4: Store Analytics (Teal #0D9488)."""

import numpy as np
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
from config import CITY_COLORS, NIGHT_STORE_COST_PER_NIGHT, PAGE_MAP, SEMANTIC
from data_loader import apply_filters

META = PAGE_MAP["stores"]
ACCENT = META["accent"]

DEFS = {
    "Night-Enabled Store": "One of 16 stores (4 per city) open from 00:00 to 03:59 IST since launch.",
    "Night Store Cost": "₹2,300 per night-enabled store per operating night (including zero-order nights). Daytime store cost is not in cost_sheet.json.",
    "Orders / Operating Night": "Night orders ÷ operating nights in the selected post-launch date range.",
}


def render(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict, filters: dict) -> None:
    render_page_header(META, filters, DEFS)
    d = apply_filters(delivered, filters, include_status=False)
    stores = dims["stores"].copy()
    if filters["global_city"]:
        stores = stores[stores["city"].isin(filters["global_city"])]
    if filters["global_store"]:
        stores = stores[stores["store_id"].isin(filters["global_store"])]

    if d.empty or stores.empty:
        render_empty_state("stores")
        return

    # Operating nights inside selected date window (>= launch date)
    d_start = max(pd.Timestamp(filters["global_date_start"]), pd.Timestamp("2026-09-28"))
    d_end = pd.Timestamp(filters["global_date_end"])
    op_nights = max((d_end - d_start).days + 1, 0) if d_end >= d_start else 0

    agg = d.groupby("store_id", as_index=False).agg(
        total_orders=("order_id", "count"),
        day_orders=("is_night", lambda s: int((~s).sum())),
        night_orders=("is_night", lambda s: int(s.sum())),
        gross_gmv=("gmv", "sum"),
        cm_total=("contribution_margin", "sum"),
    )
    st_df = stores.merge(agg, on="store_id", how="left").fillna(0)
    st_df["store_type"] = np.where(st_df["night_enabled"], "Night-Enabled", "Day-Only")
    st_df["operating_nights"] = np.where(st_df["night_enabled"], op_nights, 0)
    st_df["night_store_cost"] = st_df["operating_nights"] * NIGHT_STORE_COST_PER_NIGHT
    st_df["orders_per_night"] = np.where(st_df["operating_nights"] > 0, st_df["night_orders"] / st_df["operating_nights"], 0.0)

    rank_mode = st.segmented_control(
        "Store ranking view",
        options=["Top 10", "Bottom 10"],
        default="Top 10",
        key="stores_rank_toggle",
    ) or "Top 10"

    tab_charts, tab_table = st.tabs(["Charts", "Table"])
    with tab_charts:
        # Row 1: City store count stacked by night_enabled + Top/Bottom 10 bar
        c1, c2 = st.columns([1, 1.3])
        with c1:
            sc = stores.groupby(["city", "night_enabled"], as_index=False).size().rename(columns={"size": "stores"})
            sc["store_type"] = np.where(sc["night_enabled"], "Night-Enabled", "Day-Only")
            fig_sc = px.bar(
                sc, x="city", y="stores", color="store_type", barmode="stack",
                color_discrete_map={"Night-Enabled": SEMANTIC["Night"], "Day-Only": "#94A3B8"},
                text="stores", title="Store Count by City & Night Capability",
            )
            fig_sc.update_layout(xaxis_title="", yaxis_title="Stores")
            render_chart(fig_sc, ACCENT, 350)
        with c2:
            sub = st_df.sort_values("total_orders", ascending=(rank_mode == "Bottom 10")).head(10).sort_values("total_orders", ascending=True)
            fig_rk = px.bar(
                sub, y="store_id", x="total_orders", orientation="h",
                color="store_type", color_discrete_map={"Night-Enabled": ACCENT, "Day-Only": "#94A3B8"},
                text="total_orders", title=f"{rank_mode} Stores by Delivered Orders",
            )
            fig_rk.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
            fig_rk.update_layout(xaxis_title="Orders", yaxis_title="", xaxis_range=[0, sub["total_orders"].max() * 1.24])
            render_chart(fig_rk, ACCENT, 350)

        # Row 2: Day vs Night grouped bar + Night cost bar (night-enabled stores)
        c3, c4 = st.columns(2)
        with c3:
            dn_city = st_df.groupby("city", as_index=False)[["day_orders", "night_orders"]].sum()
            fig_dn = go.Figure()
            fig_dn.add_trace(go.Bar(name="Day", x=dn_city["city"], y=dn_city["day_orders"], marker_color=SEMANTIC["Day"]))
            fig_dn.add_trace(go.Bar(name="Night", x=dn_city["city"], y=dn_city["night_orders"], marker_color=SEMANTIC["Night"]))
            fig_dn.update_layout(barmode="group", title="Day vs Night Orders by City", yaxis_title="Orders")
            render_chart(fig_dn, ACCENT, 340)
        with c4:
            ne = st_df[st_df["night_enabled"]].copy()
            if ne.empty or op_nights == 0:
                st.info("No night-enabled operating nights inside the selected date range.")
            else:
                ne["cost_per_order"] = np.where(ne["night_orders"] > 0, ne["night_store_cost"] / ne["night_orders"], 0.0)
                ne = ne.sort_values("cost_per_order", ascending=True)
                fig_nc = go.Figure(
                    go.Bar(
                        y=ne["store_id"], x=ne["cost_per_order"], orientation="h",
                        marker_color=[CITY_COLORS.get(c, ACCENT) for c in ne["city"]],
                        text=[f"₹{v:.0f}" for v in ne["cost_per_order"]], textposition="outside",
                    )
                )
                fig_nc.update_layout(title="Night Fixed Store Cost per Order (₹)", xaxis_title="INR / Night Order", yaxis_title="", xaxis_range=[0, max(ne["cost_per_order"].max(), 1) * 1.24])
                render_chart(fig_nc, ACCENT, 380)

        # Row 3: Orders per operating night ranked bar
        ne_op = st_df[st_df["night_enabled"]].sort_values("orders_per_night", ascending=True)
        if not ne_op.empty and op_nights > 0:
            fig_op = go.Figure(
                go.Bar(
                    x=ne_op["store_id"], y=ne_op["orders_per_night"],
                    marker_color=[CITY_COLORS.get(c, ACCENT) for c in ne_op["city"]],
                    text=[f"{v:.1f}" for v in ne_op["orders_per_night"]], textposition="outside",
                )
            )
            fig_op.update_layout(title=f"Avg Night Orders per Operating Night ({op_nights} nights)", yaxis_title="Orders / Night", xaxis_title="Store", yaxis_range=[0, max(ne_op["orders_per_night"].max(), 1) * 1.22])
            render_chart(fig_op, ACCENT, 350)

    with tab_table:
        show = st_df[["store_id", "city", "store_type", "total_orders", "day_orders", "night_orders", "operating_nights", "orders_per_night", "night_store_cost", "gross_gmv"]].copy()
        show["orders_per_night"] = show["orders_per_night"].round(2)
        show["gross_gmv"] = show["gross_gmv"].round(2)
        st.dataframe(show.sort_values("total_orders", ascending=False), width="stretch", hide_index=True)
        render_download_csv(show, "store_analytics.csv", "stores_download_csv")
