"""Page 1: Executive Overview (Royal Blue #2563EB)."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from components import (
    fmt_inr,
    render_chart,
    render_download_csv,
    render_empty_state,
    render_kpi_card,
    render_page_header,
)
from config import CITY_COLORS, PAGE_MAP, SEMANTIC
from data_loader import apply_filters

META = PAGE_MAP["executive"]
ACCENT = META["accent"]

DEFS = {
    "Delivered Orders": "Unique non-test orders with status DELIVERED (refunds are linked, not separate orders).",
    "Gross GMV": "Total Gross Merchandise Value across delivered orders before refunds.",
    "Net GMV": "Gross GMV minus linked refund amounts.",
    "AOV": "Average Order Value = Gross GMV ÷ Delivered Orders.",
    "Night Share": "Share of delivered orders placed between 00:00 and 03:59 IST.",
    "On-Time %": "Delivered orders arriving on or before promised minutes (10m Day, 15m Night).",
    "Contribution Margin / Order": "Net revenue − rider cost − packaging (₹7) − allocated night store cost (₹2,300/store-night).",
    "Repeat Rate": "Active customers placing 2 or more delivered orders in the selected window.",
}


def render(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict, filters: dict) -> None:
    render_page_header(META, filters, DEFS)
    d = apply_filters(delivered, filters, include_status=False)
    m = apply_filters(merged, filters, include_status=True)

    # Keep delivered slice synced if user filtered Order Status = Refunded
    if filters["global_status"] == "Refunded":
        d = d[d["is_refunded"]]
    elif filters["global_status"] == "Cancelled":
        d = d.iloc[0:0]

    if m.empty and d.empty:
        render_empty_state("exec")
        return

    # 8 KPI cards in 2 rows of 4
    n_ord = len(d)
    gross_gmv = d["gmv"].sum() if n_ord else 0.0
    net_gmv = d["net_gmv"].sum() if n_ord else 0.0
    aov = d["gmv"].mean() if n_ord else 0.0
    night_pct = d["is_night"].mean() * 100 if n_ord else 0.0
    on_time_pct = d["on_time"].mean() * 100 if n_ord else 0.0
    cm_ord = d["contribution_margin"].mean() if n_ord else 0.0
    cm_tot = d["contribution_margin"].sum() if n_ord else 0.0
    cust_cnts = d.groupby("customer_id").size() if n_ord else pd.Series(dtype=int)
    rep_pct = (cust_cnts >= 2).mean() * 100 if len(cust_cnts) else 0.0

    r1 = st.columns(4)
    with r1[0]:
        render_kpi_card("Delivered Orders", f"{n_ord:,}", f"of {len(m):,} valid orders" if len(m) else "No delivered rows", "neutral", ACCENT)
    with r1[1]:
        render_kpi_card("Gross GMV", fmt_inr(gross_gmv, compact=True), f"Net GMV: {fmt_inr(net_gmv, compact=True)}", "good" if net_gmv > 0 else "neutral", ACCENT)
    with r1[2]:
        render_kpi_card("Average Order Value", fmt_inr(aov) if n_ord else "—", "Per delivered order", "neutral", ACCENT)
    with r1[3]:
        render_kpi_card("Night Order Share", f"{night_pct:.2f}%" if n_ord else "—", f"{int(d['is_night'].sum()):,} night orders" if n_ord else "", "neutral", SEMANTIC["Night"])

    r2 = st.columns(4)
    with r2[0]:
        render_kpi_card("On-Time Delivery", f"{on_time_pct:.2f}%" if n_ord else "—", "≤ promised SLA (10m/15m)", "good" if on_time_pct >= 75 else "warn", SEMANTIC["On Time"])
    with r2[1]:
        render_kpi_card("Contribution Margin / Order", fmt_inr(cm_ord) if n_ord else "—", f"Total: {fmt_inr(cm_tot, compact=True)}", "good" if cm_ord >= 0 else "bad", ACCENT)
    with r2[2]:
        render_kpi_card("Active Repeat Rate", f"{rep_pct:.2f}%" if len(cust_cnts) else "—", f"{len(cust_cnts):,} ordering customers", "good" if rep_pct >= 80 else "neutral", ACCENT)
    with r2[3]:
        ref_rate = (d["refund_amount"].sum() / gross_gmv * 100) if gross_gmv > 0 else 0.0
        canc_rate = ((m["status"] == "CANCELLED").mean() * 100) if len(m) else 0.0
        render_kpi_card("Refund Rate (% GMV)", f"{ref_rate:.2f}%", f"Cancel rate: {canc_rate:.2f}%", "warn" if ref_rate >= 2.2 else "neutral", SEMANTIC["Refunded"])

    tab_charts, tab_table = st.tabs(["Charts", "Table"])
    with tab_charts:
        if n_ord == 0:
            st.info("Selected status filter contains only cancelled orders. Order status breakdown is shown below.")
        else:
            # Row 1: Weekly Orders & Weekly GMV area-line charts
            wk = d.groupby("week_num", as_index=False).agg(orders=("order_id", "count"), gmv=("gmv", "sum"))
            c1, c2 = st.columns(2)
            with c1:
                fig_wo = go.Figure(
                    go.Scatter(
                        x=wk["week_num"], y=wk["orders"], mode="lines+markers",
                        fill="tozeroy", line=dict(color=ACCENT, width=2.5),
                        fillcolor="rgba(37, 99, 235, 0.14)",
                        hovertemplate="Week %{x}<br>Orders: %{y:,}<extra></extra>",
                    )
                )
                fig_wo.update_layout(title="Weekly Delivered Orders", xaxis_title="Project Week", yaxis_title="Orders")
                render_chart(fig_wo, ACCENT, 330)
            with c2:
                fig_wg = go.Figure(
                    go.Scatter(
                        x=wk["week_num"], y=wk["gmv"] / 1e5, mode="lines+markers",
                        fill="tozeroy", line=dict(color="#0D9488", width=2.5),
                        fillcolor="rgba(13, 148, 136, 0.14)",
                        hovertemplate="Week %{x}<br>GMV: ₹%{y:.2f} L<extra></extra>",
                    )
                )
                fig_wg.update_layout(title="Weekly Gross GMV (₹ Lakhs)", xaxis_title="Project Week", yaxis_title="GMV (₹ Lakhs)")
                render_chart(fig_wg, ACCENT, 330)

            # Row 2: City GMV sorted bar + Day vs Night grouped bar
            c3, c4 = st.columns(2)
            with c3:
                cg = d.groupby("city", as_index=False).agg(gmv=("gmv", "sum"), net_gmv=("net_gmv", "sum")).sort_values("gmv", ascending=True)
                fig_cg = go.Figure(
                    go.Bar(
                        y=cg["city"], x=cg["gmv"] / 1e5, orientation="h",
                        marker_color=[CITY_COLORS.get(c, ACCENT) for c in cg["city"]],
                        text=[f"₹{v / 1e5:.1f} L" for v in cg["gmv"]],
                        textposition="outside",
                        hovertemplate="%{y}<br>Gross GMV: ₹%{x:.2f} L<extra></extra>",
                    )
                )
                fig_cg.update_layout(title="Gross GMV by City (₹ Lakhs)", xaxis_title="GMV (₹ Lakhs)", yaxis_title="", xaxis_range=[0, (cg["gmv"].max() / 1e5) * 1.22])
                render_chart(fig_cg, ACCENT, 330)
            with c4:
                dn = d.groupby("period", as_index=False).agg(orders=("order_id", "count"), aov=("gmv", "mean"), cm=("contribution_margin", "mean"))
                fig_dn = go.Figure()
                for _, row in dn.iterrows():
                    fig_dn.add_trace(
                        go.Bar(
                            name=row["period"],
                            x=["AOV (₹)", "CM / Order (₹)", "Orders (K)"],
                            y=[row["aov"], row["cm"], row["orders"] / 1000.0],
                            marker_color=SEMANTIC[row["period"]],
                            text=[f"₹{row['aov']:.0f}", f"₹{row['cm']:.1f}", f"{row['orders']/1000:.1f}K"],
                            textposition="outside",
                        )
                    )
                fig_dn.update_layout(barmode="group", title="Day vs Night Comparison", yaxis_title="Value")
                render_chart(fig_dn, ACCENT, 330)

        # Row 3: Order Status Donut
        st_cnt = m["display_status"].value_counts().reset_index()
        st_cnt.columns = ["status", "orders"]
        c5, c6 = st.columns(2)
        with c5:
            fig_st = px.pie(
                st_cnt, names="status", values="orders", hole=0.58,
                color="status",
                color_discrete_map={
                    "Delivered": SEMANTIC["Delivered"],
                    "Refunded": SEMANTIC["Refunded"],
                    "Cancelled": SEMANTIC["Cancelled"],
                },
                title="Order Status Breakdown (Valid Orders)",
            )
            fig_st.update_traces(textinfo="percent+label", hovertemplate="%{label}: %{value:,} (%{percent})<extra></extra>")
            render_chart(fig_st, ACCENT, 340)
        with c6:
            st.markdown(
                """
                <div class="z-card" style="margin-top:0.2rem; height:320px; display:flex; flex-direction:column; justify-content:center;">
                    <div style="font-size:0.78rem; font-weight:700; color:#2563EB; text-transform:uppercase; letter-spacing:0.04em;">Executive Takeaway</div>
                    <div style="font-size:1.15rem; font-weight:800; color:#0F172A; margin:0.35rem 0 0.6rem 0;">Modify & Consolidate Night Operations</div>
                    <div style="font-size:0.89rem; color:#334155; line-height:1.55;">
                        • <b>Demand is sticky</b> — night orders repeat strongly and show no daytime cannibalization.<br>
                        • <b>Profit is dragged down</b> by fixed store costs in low-density cities and the blanket free-delivery offer.<br>
                        • <b>Ending free delivery</b> turns Bengaluru profitable and brings Mumbai near break-even.<br>
                        • Use the <b>Data Decision Assistant AI</b> page to explore any question interactively.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab_table:
        summary_tbl = (
            d.groupby(["city", "period"], as_index=False)
            .agg(
                delivered_orders=("order_id", "count"),
                gross_gmv=("gmv", "sum"),
                net_gmv=("net_gmv", "sum"),
                aov=("gmv", "mean"),
                on_time_pct=("on_time", lambda s: s.mean() * 100),
                cm_per_order=("contribution_margin", "mean"),
                total_cm=("contribution_margin", "sum"),
            )
            .round(2)
        ) if n_ord else pd.DataFrame()
        st.dataframe(summary_tbl, width="stretch", hide_index=True)
        if not summary_tbl.empty:
            render_download_csv(summary_tbl, "executive_summary.csv", "exec_download_csv")
