"""Page 7: Financial / Unit Economics (Emerald #059669)."""

import pandas as pd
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

META = PAGE_MAP["financial"]
ACCENT = META["accent"]

DEFS = {
    "Net Revenue": "22% × (GMV − discount) + delivery fee.",
    "Rider Cost": "Hourly rate from cost_rider_by_hour.csv (₹58 night 00–03, ₹42 late 22–23, ₹34 day 06–21).",
    "Packaging Cost": "₹7.00 per delivered order.",
    "Night Store Cost": "₹2,300 per night-enabled store per night (00:00–03:59 IST) since launch, spread over orders.",
    "Contribution Margin": "Net revenue − rider cost − packaging − allocated night store cost.",
}


def render(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict, filters: dict) -> None:
    render_page_header(META, filters, DEFS)
    d = apply_filters(delivered, filters, include_status=False)
    if d.empty:
        render_empty_state("fin")
        return

    # 7 KPI cards (row of 4 + row of 3)
    tot_net_rev = d["net_revenue"].sum()
    tot_rider = d["rider_cost_per_order"].sum()
    tot_pkg = d["packaging_cost"].sum()
    tot_store = d["night_store_cost_alloc"].sum()
    tot_cm = d["contribution_margin"].sum()
    cm_ord = d["contribution_margin"].mean()
    cm_margin_pct = (tot_cm / d["gmv"].sum() * 100) if d["gmv"].sum() > 0 else 0.0

    r1 = st.columns(4)
    with r1[0]:
        render_kpi_card("Net Revenue", fmt_inr(tot_net_rev, compact=True), f"{fmt_inr(tot_net_rev/len(d))} / order", "good", ACCENT)
    with r1[1]:
        render_kpi_card("Rider Cost", fmt_inr(tot_rider, compact=True), f"{fmt_inr(tot_rider/len(d))} / order", "neutral", "#475569")
    with r1[2]:
        render_kpi_card("Packaging Cost", fmt_inr(tot_pkg, compact=True), "₹7.00 / order", "neutral", "#475569")
    with r1[3]:
        render_kpi_card("Night Store Cost", fmt_inr(tot_store, compact=True), "₹2,300 / store-night", "warn" if tot_store > 0 else "neutral", SEMANTIC["Night"])

    r2 = st.columns(3)
    with r2[0]:
        render_kpi_card("Total Contribution Margin", fmt_inr(tot_cm, compact=True), f"{cm_margin_pct:.2f}% of GMV", "good" if tot_cm >= 0 else "bad", ACCENT)
    with r2[1]:
        render_kpi_card("CM per Order", fmt_inr(cm_ord), "After all direct & night store costs", "good" if cm_ord >= 0 else "bad", ACCENT)
    with r2[2]:
        ref_adj_cm = d["cm_after_refund"].mean()
        render_kpi_card("Refund-Adjusted CM / Ord", fmt_inr(ref_adj_cm), "Deducting 22% GM on refunds", "good" if ref_adj_cm >= 0 else "bad", SEMANTIC["Refunded"])

    tab_charts, tab_table = st.tabs(["Charts", "Table"])
    with tab_charts:
        # Row 1: Revenue trend line + Day vs Night grouped bar
        c1, c2 = st.columns(2)
        with c1:
            wk = d.groupby("week_num", as_index=False).agg(net_rev=("net_revenue", "sum"), cm=("contribution_margin", "sum"))
            fig_rt = go.Figure()
            fig_rt.add_trace(go.Scatter(name="Net Revenue (₹ L)", x=wk["week_num"], y=wk["net_rev"] / 1e5, mode="lines+markers", line=dict(color=ACCENT, width=2.5)))
            fig_rt.add_trace(go.Scatter(name="Contribution Margin (₹ L)", x=wk["week_num"], y=wk["cm"] / 1e5, mode="lines+markers", line=dict(color="#0F172A", width=2.5, dash="dash")))
            fig_rt.update_layout(title="Weekly Net Revenue & Contribution Margin", xaxis_title="Project Week", yaxis_title="₹ Lakhs")
            render_chart(fig_rt, ACCENT, 340)
        with c2:
            dn = d.groupby("period", as_index=False).agg(net_rev=("net_revenue", "mean"), rider=("rider_cost_per_order", "mean"), store=("night_store_cost_alloc", "mean"), cm=("contribution_margin", "mean"))
            fig_dn = go.Figure()
            for _, row in dn.iterrows():
                fig_dn.add_trace(go.Bar(name=row["period"], x=["Net Rev", "Rider Cost", "Store Alloc", "CM / Order"], y=[row["net_rev"], row["rider"], row["store"], row["cm"]], marker_color=SEMANTIC[row["period"]], text=[f"₹{v:.1f}" for v in [row["net_rev"], row["rider"], row["store"], row["cm"]]], textposition="outside"))
            fig_dn.update_layout(barmode="group", title="Day vs Night Unit Economics (₹ / Order)", yaxis_title="INR / Order")
            render_chart(fig_dn, ACCENT, 340)

        # Row 2: Exact reconciling margin waterfall + City margin bar
        c3, c4 = st.columns(2)
        with c3:
            # Verify exact reconciliation: net_rev - rider - pkg - store == cm
            assert abs((tot_net_rev - tot_rider - tot_pkg - tot_store) - tot_cm) < 0.05
            fig_wf = go.Figure(
                go.Waterfall(
                    orientation="v",
                    measure=["relative", "relative", "relative", "relative", "total"],
                    x=["Net Revenue", "Rider Cost", "Packaging", "Night Store", "Contribution Margin"],
                    y=[tot_net_rev / 1e5, -tot_rider / 1e5, -tot_pkg / 1e5, -tot_store / 1e5, tot_cm / 1e5],
                    text=[f"{tot_net_rev/1e5:+.1f}L", f"{-tot_rider/1e5:+.1f}L", f"{-tot_pkg/1e5:+.1f}L", f"{-tot_store/1e5:+.1f}L", f"{tot_cm/1e5:+.1f}L"],
                    textposition="outside",
                    increasing=dict(marker=dict(color=ACCENT)),
                    decreasing=dict(marker=dict(color="#DC2626")),
                    totals=dict(marker=dict(color="#0F172A")),
                )
            )
            fig_wf.update_layout(title="Margin Waterfall (₹ Lakhs, Exact Reconciliation)", yaxis_title="₹ Lakhs", showlegend=False)
            render_chart(fig_wf, ACCENT, 360)
        with c4:
            cc = d.groupby("city", as_index=False).agg(cm_ord=("contribution_margin", "mean"), cm_tot=("contribution_margin", "sum")).sort_values("cm_ord")
            fig_cc = go.Figure(
                go.Bar(
                    x=cc["city"], y=cc["cm_ord"],
                    marker_color=["#DC2626" if v < 0 else CITY_COLORS.get(c, ACCENT) for c, v in zip(cc["city"], cc["cm_ord"])],
                    text=[f"₹{v:.2f}" for v in cc["cm_ord"]], textposition="outside",
                )
            )
            fig_cc.add_hline(y=0, line_color="#334155", line_width=1)
            fig_cc.update_layout(title="Contribution Margin per Order by City", yaxis_title="INR / Order")
            render_chart(fig_cc, ACCENT, 360)

        # Row 3: Night store cost bar by city
        n_cost_city = d[d["is_night"]].groupby("city", as_index=False).agg(store_cost=("night_store_cost_alloc", "sum"), orders=("order_id", "count"))
        if not n_cost_city.empty:
            n_cost_city["cost_per_ord"] = n_cost_city["store_cost"] / n_cost_city["orders"]
            fig_nc = go.Figure(
                go.Bar(
                    x=n_cost_city["city"], y=n_cost_city["cost_per_ord"],
                    marker_color=[CITY_COLORS.get(c, ACCENT) for c in n_cost_city["city"]],
                    text=[f"₹{v:.2f}/ord ({fmt_inr(t, True)})" for v, t in zip(n_cost_city["cost_per_ord"], n_cost_city["store_cost"])],
                    textposition="outside",
                )
            )
            fig_nc.update_layout(title="Night Fixed Store Cost per Order by City", yaxis_title="INR / Night Order", yaxis_range=[0, n_cost_city["cost_per_ord"].max() * 1.25])
            render_chart(fig_nc, ACCENT, 340)

    with tab_table:
        st_fin = d.groupby(["store_id", "city", "night_enabled"], as_index=False).agg(
            orders=("order_id", "count"),
            gmv=("gmv", "sum"),
            net_revenue=("net_revenue", "sum"),
            rider_cost=("rider_cost_per_order", "sum"),
            packaging_cost=("packaging_cost", "sum"),
            night_store_cost=("night_store_cost_alloc", "sum"),
            total_cm=("contribution_margin", "sum"),
            cm_per_order=("contribution_margin", "mean"),
        ).round(2).sort_values("cm_per_order", ascending=False)
        st.dataframe(st_fin, width="stretch", hide_index=True)
        render_download_csv(st_fin, "store_financials.csv", "fin_download_csv")
