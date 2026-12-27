"""Zippto Night Owl — 9-Page Interactive Streamlit + Plotly Dashboard."""

import os
import streamlit as st

from components import inject_css, reset_filters_callback
from config import DEFAULT_FILTERS, PAGES
from data_loader import load_delivered, load_dims, load_merged
from views import (
    p1_executive,
    p2_orders,
    p3_customers,
    p4_stores,
    p5_riders,
    p6_experiment,
    p7_financial,
    p8_data_quality,
    p9_ai_assistant,
)

st.set_page_config(
    page_title="Zippto Night Owl — Operations & Finance BI",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS_PATH = os.path.join(os.path.dirname(__file__), "styles.css")
inject_css(CSS_PATH)

# Initialize persistent global filter state
for key, default_val in DEFAULT_FILTERS.items():
    if key not in st.session_state:
        st.session_state[key] = list(default_val) if isinstance(default_val, list) else default_val

# Load validated datasets (cached)
delivered = load_delivered()
merged = load_merged()
dims = load_dims()

ALL_CITIES = sorted(dims["stores"]["city"].unique().tolist())
ALL_STORES = sorted(dims["stores"]["store_id"].unique().tolist())
MIN_DATE = DEFAULT_FILTERS["global_date_start"]
MAX_DATE = DEFAULT_FILTERS["global_date_end"]

# Dark Night-Sky Left Rail Sidebar
with st.sidebar:
    st.markdown(
        """
        <div class="z-brand">
            <div class="z-brand-row">
                <span class="z-brand-mark">🦉</span>
                <div>
                    <div class="z-brand-title">Zippto Night Owl</div>
                    <div class="z-brand-sub">Operations &amp; Finance BI</div>
                </div>
            </div>
        </div>
        <div class="z-nav-label">Pages</div>
        """,
        unsafe_allow_html=True,
    )

    page_labels = [f"{p['icon']}  {p['label']}" for p in PAGES]
    selected_label = st.radio("Navigate", page_labels, index=0, key="nav_page", label_visibility="collapsed")
    page_idx = page_labels.index(selected_label)
    current_page = PAGES[page_idx]
    pid = current_page["id"]

    # Bind active page accent color cleanly
    st.markdown(
        f"""
        <style>
        :root {{ --accent: {current_page['accent']}; }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    # Show only applicable filters per page
    if pid in ("data_quality", "ai_assistant"):
        st.caption("Global filters apply to analytical pages (Executive through Financial).")
    else:
        st.markdown('<div class="z-nav-label" style="padding-left:0;">Filters</div>', unsafe_allow_html=True)
        d_start = st.date_input("Start date", min_value=MIN_DATE, max_value=MAX_DATE, key="global_date_start")
        d_end = st.date_input("End date", min_value=MIN_DATE, max_value=MAX_DATE, key="global_date_end")
        if d_start > d_end:
            st.warning("Start date is after end date.")
        st.multiselect("City", ALL_CITIES, key="global_city", placeholder="All cities")
        st.selectbox("Day / Night", ["All", "Day", "Night"], key="global_period")
        if pid in ("executive", "orders"):
            st.selectbox("Order status", ["All", "Delivered", "Refunded", "Cancelled"], key="global_status")
        if pid in ("executive", "orders", "stores", "riders", "financial"):
            st.multiselect("Store", ALL_STORES, key="global_store", placeholder="All stores")
        if pid in ("executive", "orders", "experiment", "financial"):
            st.selectbox("Experiment group", ["All", "control", "free_delivery"], key="global_exp")

        st.button("Reset filters", key="global_reset", use_container_width=True, on_click=reset_filters_callback)

    st.divider()
    st.caption("Data window: 3 Aug – 22 Nov 2026 (IST)\nNight launch: 28 Sep 2026 · 16 weeks")

filters = {k: st.session_state[k] for k in DEFAULT_FILTERS}

ROUTER = {
    "executive": p1_executive.render,
    "orders": p2_orders.render,
    "customers": p3_customers.render,
    "stores": p4_stores.render,
    "riders": p5_riders.render,
    "experiment": p6_experiment.render,
    "financial": p7_financial.render,
    "data_quality": p8_data_quality.render,
    "ai_assistant": p9_ai_assistant.render,
}

ROUTER[pid](delivered, merged, dims, filters)

st.markdown(
    """
    <div class="z-footer">
        <span>Zippto Night Owl Analytics · Cleaned dataset (316,981 delivered orders)</span>
        <span>All timestamps normalized to Asia/Kolkata (IST) · Night window 00:00–03:59</span>
    </div>
    """,
    unsafe_allow_html=True,
)
