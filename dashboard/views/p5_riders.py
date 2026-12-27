"""Page 5: Rider & Delivery (Orange #EA580C)."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from components import (
    render_chart,
    render_download_csv,
    render_empty_state,
    render_kpi_card,
    render_page_header,
)
from config import PAGE_MAP, SEMANTIC
from data_loader import apply_filters

META = PAGE_MAP["riders"]
ACCENT = META["accent"]

DEFS = {
    "Delay Minutes": "Actual delivered_minutes minus promised_minutes. Negative = early; positive = late.",
    "On-Time Delivery %": "Share of delivered orders with delivered_minutes <= promised_minutes.",
    "SLA Difference": "Day promises 10 minutes; Night promises 15 minutes.",
    "Rider Workload": "Total delivered orders handled by each rider inside the selected filter window.",
}


def render(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict, filters: dict) -> None:
    render_page_header(META, filters, DEFS)
    d = apply_filters(delivered, filters, include_status=False)
    if d.empty:
        render_empty_state("riders")
        return

    # 4 KPI cards
    on_time_pct = d["on_time"].mean() * 100
    late_cnt = int(d["is_late"].sum())
    avg_deliv = d["delivered_minutes"].mean()
    avg_delay = d["delay_minutes"].mean()
    active_riders = d["rider_id"].nunique()

    k = st.columns(4)
    with k[0]:
        render_kpi_card("On-Time Delivery %", f"{on_time_pct:.2f}%", f"{late_cnt:,} late orders", "good" if on_time_pct >= 75 else "warn", SEMANTIC["On Time"])
    with k[1]:
        render_kpi_card("Avg Actual Delivery", f"{avg_deliv:.2f} min", f"Promised avg: {d['promised_minutes'].mean():.2f} min", "neutral", ACCENT)
    with k[2]:
        render_kpi_card("Mean Delay", f"{avg_delay:+.2f} min", "Actual − Promised", "good" if avg_delay <= 0 else "bad", ACCENT)
    with k[3]:
        render_kpi_card("Active Riders", f"{active_riders:,}", f"{len(d)/active_riders:,.1f} orders / rider", "neutral", ACCENT)

    tab_charts, tab_table = st.tabs(["Charts", "Table"])
    with tab_charts:
        # Row 1: Actual vs Promised dumbbell chart by city + City on-time bar
        c1, c2 = st.columns(2)
        with c1:
            cd = d.groupby("city", as_index=False).agg(
                promised=("promised_minutes", "mean"),
                actual=("delivered_minutes", "mean"),
            ).sort_values("city")
            fig_db = go.Figure()
            for _, row in cd.iterrows():
                fig_db.add_trace(
                    go.Scatter(
                        x=[row["promised"], row["actual"]],
                        y=[row["city"], row["city"]],
                        mode="lines",
                        line=dict(color="#CBD5E1", width=4),
                        showlegend=False,
                        hoverinfo="skip",
                    )
                )
            fig_db.add_trace(
                go.Scatter(
                    name="Promised (SLA)", x=cd["promised"], y=cd["city"],
                    mode="markers", marker=dict(size=12, color="#475569"),
                    hovertemplate="%{y}<br>Promised: %{x:.2f} min<extra></extra>",
                )
            )
            fig_db.add_trace(
                go.Scatter(
                    name="Actual Delivered", x=cd["actual"], y=cd["city"],
                    mode="markers", marker=dict(size=12, color=ACCENT),
                    hovertemplate="%{y}<br>Actual: %{x:.2f} min<extra></extra>",
                )
            )
            fig_db.update_layout(title="Actual vs Promised Delivery Time by City (Dumbbell)", xaxis_title="Minutes", yaxis_title="")
            render_chart(fig_db, ACCENT, 340)
        with c2:
            co = d.groupby("city", as_index=False).agg(on_time_pct=("on_time", lambda s: s.mean() * 100)).sort_values("on_time_pct", ascending=False)
            fig_ot = go.Figure(
                go.Bar(
                    x=co["city"], y=co["on_time_pct"],
                    marker_color=SEMANTIC["On Time"],
                    text=[f"{v:.2f}%" for v in co["on_time_pct"]],
                    textposition="outside",
                )
            )
            fig_ot.update_layout(title="On-Time Delivery % by City", yaxis_title="On-Time %", yaxis_range=[0, 105])
            render_chart(fig_ot, ACCENT, 340)

        # Row 2: Hourly delay line + Store delay heatmap
        c3, c4 = st.columns(2)
        with c3:
            hr = d.groupby(["hour_ist", "period"], as_index=False).agg(
                mean_delay=("delay_minutes", "mean"),
                late_pct=("is_late", lambda s: s.mean() * 100),
            ).sort_values("hour_ist")
            fig_hr = go.Figure()
            for p in ["Night", "Day"]:
                sub = hr[hr["period"] == p]
                if not sub.empty:
                    fig_hr.add_trace(
                        go.Scatter(
                            name=f"{p} ({'15m' if p=='Night' else '10m'} SLA)",
                            x=sub["hour_ist"], y=sub["mean_delay"],
                            mode="lines+markers",
                            line=dict(color=SEMANTIC[p], width=2.5),
                            hovertemplate=f"{p} — Hour %{{x}}:00<br>Mean delay: %{{y:+.2f}} min<extra></extra>",
                        )
                    )
            fig_hr.add_hline(y=0, line_dash="dash", line_color="#64748B", line_width=1)
            fig_hr.update_layout(title="Average Delay by Hour (IST, Separate SLAs)", xaxis_title="Hour (IST)", yaxis_title="Mean Delay (min)", xaxis=dict(dtick=2))
            render_chart(fig_hr, ACCENT, 360)
        with c4:
            piv = d.pivot_table(index="store_id", columns="period", values="delay_minutes", aggfunc="mean")
            fig_hm = px.imshow(
                piv, color_continuous_scale="RdYlGn_r", aspect="auto", text_auto=".2f",
                labels=dict(x="Period", y="Store ID", color="Mean Delay (min)"),
                title="Store Mean Delay Heatmap (Day vs Night)",
            )
            render_chart(fig_hm, ACCENT, 430)

    with tab_table:
        riders_tbl = d.groupby(["rider_id", "city"], as_index=False).agg(
            orders=("order_id", "count"),
            on_time_pct=("on_time", lambda s: round(s.mean() * 100, 2)),
            avg_delivered_min=("delivered_minutes", lambda s: round(s.mean(), 2)),
            mean_delay_min=("delay_minutes", lambda s: round(s.mean(), 2)),
        ).sort_values("on_time_pct", ascending=False)
        st.dataframe(
            riders_tbl,
            width="stretch",
            hide_index=True,
            column_config={
                "on_time_pct": st.column_config.ProgressColumn(
                    "On-Time %", format="%.1f%%", min_value=0, max_value=100,
                ),
                "orders": st.column_config.NumberColumn("Orders", format="%d"),
                "avg_delivered_min": st.column_config.NumberColumn("Avg Delivered (m)", format="%.2f"),
                "mean_delay_min": st.column_config.NumberColumn("Mean Delay (m)", format="%+.2f"),
            },
        )
        render_download_csv(riders_tbl, "rider_delivery_performance.csv", "riders_download_csv")
