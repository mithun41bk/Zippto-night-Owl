"""Reusable UI components: headers, KPI cards, popovers, chart/table wrappers, empty state."""

import pandas as pd
import streamlit as st
from config import BORDER_COLOR, DEFAULT_FILTERS, GRID_COLOR, base_plotly_layout


def inject_css(css_path: str) -> None:
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def reset_filters_callback() -> None:
    for k, v in DEFAULT_FILTERS.items():
        st.session_state[k] = list(v) if isinstance(v, list) else v


def active_filter_chips(filters: dict) -> list[str]:
    chips = [f"{filters['global_date_start']} to {filters['global_date_end']}"]
    chips.append(", ".join(filters["global_city"]) if filters["global_city"] else "All cities")
    chips.append(f"Period: {filters['global_period']}")
    if filters["global_status"] != "All":
        chips.append(f"Status: {filters['global_status']}")
    if filters["global_store"]:
        chips.append(f"{len(filters['global_store'])} store(s)")
    if filters["global_exp"] != "All":
        chips.append(f"Group: {filters['global_exp']}")
    return chips


def render_page_header(page_meta: dict, filters: dict, definitions: dict[str, str]) -> None:
    accent = page_meta["accent"]
    chips_html = "".join(f'<span class="z-chip">{c}</span>' for c in active_filter_chips(filters))
    col_l, col_r = st.columns([5.6, 1.3], vertical_alignment="center")
    with col_l:
        with st.container(key=f"{page_meta['id']}_header_box"):
            st.markdown(
                f"""
                <div class="z-header" style="border-left-color: {accent};">
                    <div class="z-header-top">
                        <div class="z-header-title-wrap">
                            <span class="z-header-dot" style="background: {accent};"></span>
                            <h1 class="z-header-title">{page_meta['label']}</h1>
                        </div>
                    </div>
                    <p class="z-header-sub">{page_meta['desc']}</p>
                    <div class="z-chips">{chips_html}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    with col_r:
        with st.popover("Metric definitions", use_container_width=True):
            for term, desc in definitions.items():
                st.markdown(f"**{term}** — {desc}")


def render_kpi_card(
    label: str,
    value: str,
    delta: str = "",
    delta_tone: str = "neutral",
    accent: str = "#2563EB",
) -> None:
    tone_cls = {
        "good": "z-delta-good",
        "bad": "z-delta-bad",
        "warn": "z-delta-warn",
    }.get(delta_tone, "")
    delta_html = f'<div class="z-kpi-delta {tone_cls}">{delta}</div>' if delta else ""
    st.markdown(
        f"""
        <div class="z-kpi" style="--a: {accent};">
            <div>
                <div class="z-kpi-label">{label}</div>
                <div class="z-kpi-value">{value}</div>
            </div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_not_available(label: str, reason: str = "Not provided in source datasets.") -> None:
    st.markdown(
        f"""
        <div class="z-na">
            <div style="font-weight:600; color:#334155;">{label}</div>
            <div style="font-size:0.86rem; margin-top:3px;">Not available</div>
            <div style="font-size:0.74rem; color:#94A3B8; margin-top:2px;">{reason}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chart(fig, accent: str = "#2563EB", height: int = 350) -> None:
    layout = base_plotly_layout(accent=accent, height=height)
    existing_legend = fig.layout.legend.to_plotly_json() if fig.layout.legend else {}
    merged_legend = dict(layout["legend"])
    merged_legend.update(existing_legend)

    fig.update_layout(
        font=layout["font"],
        paper_bgcolor=layout["paper_bgcolor"],
        plot_bgcolor=layout["plot_bgcolor"],
        hoverlabel=layout["hoverlabel"],
        colorway=layout["colorway"],
        height=height,
        margin=layout["margin"],
        legend=merged_legend,
        hoverlabel_namelength=-1,
    )
    if fig.layout.title and fig.layout.title.text:
        fig.update_layout(
            title=dict(
                text=fig.layout.title.text,
                font=dict(size=13.5, color="#0F172A"),
                x=0.01,
                xanchor="left",
            )
        )
    fig.update_traces(marker_cornerradius=4, selector=dict(type="bar"))
    fig.update_xaxes(
        gridcolor=GRID_COLOR,
        linecolor=BORDER_COLOR,
        tickfont=dict(size=11, color="#475569"),
        showspikes=True,
        spikemode="across",
        spikethickness=1,
        spikedash="dot",
        spikecolor="#CBD5E1",
    )
    fig.update_yaxes(
        gridcolor=GRID_COLOR,
        tickfont=dict(size=11, color="#475569"),
    )
    st.plotly_chart(
        fig,
        width="stretch",
        config={
            "displayModeBar": "hover",
            "displaylogo": False,
            "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
        },
    )


def render_empty_state(page_id: str) -> None:
    st.markdown(
        """
        <div class="z-card" style="text-align:center; padding:2.4rem 1.5rem;">
            <div style="font-size:1.05rem; font-weight:600; color:#0F172A;">
                No orders match the current filters
            </div>
            <div style="font-size:0.85rem; color:#64748B; margin-top:0.3rem;">
                Expand the date range or clear one or more sidebar filters to view results.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.button("Reset filters", key=f"{page_id}_empty_reset", on_click=reset_filters_callback)


def render_download_csv(df: pd.DataFrame, filename: str, key: str, label: str = "Download CSV") -> None:
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(label=label, data=csv_bytes, file_name=filename, mime="text/csv", key=key)


def fmt_inr(val: float, compact: bool = False) -> str:
    sign = "-" if val < 0 else ""
    av = abs(val)
    if compact:
        if av >= 1e7:
            return f"{sign}₹{av / 1e7:.2f} Cr"
        if av >= 1e5:
            return f"{sign}₹{av / 1e5:.2f} L"
        if av >= 1e3:
            return f"{sign}₹{av / 1e3:.1f}K"
    return f"{sign}₹{av:,.2f}"
