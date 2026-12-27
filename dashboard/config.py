"""Central design tokens, page themes, fixed semantic colours, and Plotly template."""

from datetime import date

# Core neutral palette
SIDEBAR_BG = "#0B1120"
SIDEBAR_SURFACE = "#131D33"
SIDEBAR_BORDER = "#1E293B"
SIDEBAR_TEXT = "#E2E8F0"
SIDEBAR_MUTED = "#94A3B8"

APP_BG = "#F5F7FA"
CARD_BG = "#FFFFFF"
SUBTLE_BG = "#F8FAFC"
BORDER_COLOR = "#E5E7EB"
GRID_COLOR = "#EEF1F5"

TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"
TEXT_MUTED = "#64748B"

# Fixed semantic meanings across ALL pages
SEMANTIC = {
    "Day": "#E59400",
    "Night": "#4F46E5",
    "Delivered": "#16A34A",
    "On Time": "#16A34A",
    "Cancelled": "#DC2626",
    "Late": "#DC2626",
    "Refunded": "#EA580C",
    "Control": "#64748B",
    "Free Delivery": "#0891B2",
    "NO_PROMO": "#94A3B8",
    "SAVE15": "#0284C7",
    "NIGHT15": "#7C3AED",
}

CITY_COLORS = {
    "Bengaluru": "#2563EB",
    "Mumbai": "#0D9488",
    "Gurugram": "#EA580C",
    "Hyderabad": "#7C3AED",
}

# Page registry: id, nav label, icon, accent colour, subtitle
PAGES = [
    {
        "id": "executive",
        "label": "Executive Overview",
        "icon": "📊",
        "accent": "#2563EB",
        "accent2": "#1D4ED8",
        "desc": "Orders, revenue, night share, delivery reliability, and profitability at a glance.",
    },
    {
        "id": "orders",
        "label": "Order Analytics",
        "icon": "🛒",
        "accent": "#7C3AED",
        "accent2": "#6D28D9",
        "desc": "City demand, hourly patterns, order trends, average order value, and promo usage.",
    },
    {
        "id": "customers",
        "label": "Customer Analytics",
        "icon": "👥",
        "accent": "#DB2777",
        "accent2": "#BE185D",
        "desc": "Active base, repeat behavior, order frequency, tenure, and signup-to-first-order timing.",
    },
    {
        "id": "stores",
        "label": "Store Analytics",
        "icon": "🏪",
        "accent": "#0D9488",
        "accent2": "#0F766E",
        "desc": "Store footprint, night-enabled capacity, operating costs, and store-level demand.",
    },
    {
        "id": "riders",
        "label": "Rider & Delivery",
        "icon": "🛵",
        "accent": "#EA580C",
        "accent2": "#C2410C",
        "desc": "Promised vs actual delivery times, on-time rates, rider workload, and delay heatmaps.",
    },
    {
        "id": "experiment",
        "label": "Experiment",
        "icon": "🧪",
        "accent": "#0891B2",
        "accent2": "#0E7490",
        "desc": "Free-delivery A/B test impact, statistical tests, confidence intervals, and weekly decay.",
    },
    {
        "id": "financial",
        "label": "Financial",
        "icon": "💰",
        "accent": "#059669",
        "accent2": "#047857",
        "desc": "Unit economics, contribution margin waterfall, city profitability, and break-even density.",
    },
    {
        "id": "data_quality",
        "label": "Data Quality",
        "icon": "🛡️",
        "accent": "#475569",
        "accent2": "#334155",
        "desc": "Raw-to-clean audit trail, duplicates, timezone fixes, missing values, and data issues.",
    },
    {
        "id": "ai_assistant",
        "label": "Data Decision Assistant AI",
        "icon": "🤖",
        "accent": "#4F46E5",
        "accent2": "#4338CA",
        "desc": "Key decision visuals plus a live search bar grounded strictly in verified dataset numbers.",
    },
]

PAGE_MAP = {p["id"]: p for p in PAGES}

# Default global filter state
DEFAULT_FILTERS = {
    "global_date_start": date(2026, 8, 3),
    "global_date_end": date(2026, 11, 22),
    "global_city": [],
    "global_period": "All",
    "global_status": "All",
    "global_store": [],
    "global_exp": "All",
}

LAUNCH_DATE = "2026-09-28"
NIGHT_STORE_COST_PER_NIGHT = 2300.0
PACKAGING_COST_PER_ORDER = 7.0
GROSS_MARGIN_RATE = 0.22


def base_plotly_layout(accent: str = "#2563EB", height: int = 360) -> dict:
    """Clean, cohesive Plotly layout applied across every chart."""
    return dict(
        font=dict(
            family="'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
            size=12,
            color=TEXT_PRIMARY,
        ),
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        colorway=[accent, "#0D9488", "#E59400", "#EA580C", "#7C3AED", "#DB2777"],
        height=height,
        margin=dict(l=48, r=20, t=68, b=44),
        title=dict(
            font=dict(size=13.5, color=TEXT_PRIMARY, weight=600),
            x=0.01,
            xanchor="left",
            y=0.96,
            yanchor="top",
        ),
        legend=dict(
            bgcolor="rgba(255,255,255,0)",
            borderwidth=0,
            font=dict(size=11, color=TEXT_SECONDARY),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
        ),
        hoverlabel=dict(
            bgcolor=SIDEBAR_BG,
            font_color="#FFFFFF",
            font_size=12,
            font_family="'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
            bordercolor=SIDEBAR_BORDER,
        ),
        xaxis=dict(
            gridcolor=GRID_COLOR,
            linecolor=BORDER_COLOR,
            zeroline=False,
            tickfont=dict(size=11, color=TEXT_SECONDARY),
            title_font=dict(size=11.5, color=TEXT_SECONDARY),
        ),
        yaxis=dict(
            gridcolor=GRID_COLOR,
            linecolor="rgba(0,0,0,0)",
            zeroline=True,
            zerolinecolor=BORDER_COLOR,
            tickfont=dict(size=11, color=TEXT_SECONDARY),
            title_font=dict(size=11.5, color=TEXT_SECONDARY),
        ),
    )
