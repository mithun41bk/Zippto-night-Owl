"""Central design tokens, page themes, fixed semantic colours, and Plotly template."""

from datetime import date

# Global palette
SIDEBAR_BG = "#0F172A"
SIDEBAR_TEXT = "#E2E8F0"
SIDEBAR_MUTED = "#94A3B8"
APP_BG = "#F8FAFC"
CARD_BG = "#FFFFFF"
BORDER_COLOR = "#E2E8F0"
TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"
TEXT_MUTED = "#64748B"

# Fixed semantic meanings across ALL pages
SEMANTIC = {
    "Day": "#F59E0B",
    "Night": "#4F46E5",
    "Delivered": "#16A34A",
    "On Time": "#16A34A",
    "Cancelled": "#DC2626",
    "Late": "#DC2626",
    "Refunded": "#EA580C",
    "Control": "#64748B",
    "Free Delivery": "#0891B2",
    "NO_PROMO": "#94A3B8",
    "SAVE15": "#0EA5E9",
    "NIGHT15": "#7C3AED",
}

CITY_COLORS = {
    "Bengaluru": "#2563EB",
    "Mumbai": "#0D9488",
    "Gurugram": "#F59E0B",
    "Hyderabad": "#DC2626",
}

# Page registry: id, nav label, icon, accent colour, subtitle
PAGES = [
    {
        "id": "executive",
        "label": "Executive Overview",
        "icon": "📊",
        "accent": "#2563EB",
        "desc": "High-level view of orders, revenue, night share, delivery reliability, and profitability.",
    },
    {
        "id": "orders",
        "label": "Order Analytics",
        "icon": "🛒",
        "accent": "#7C3AED",
        "desc": "City demand, hourly patterns, order trends, Average Order Value, and promo usage.",
    },
    {
        "id": "customers",
        "label": "Customer Analytics",
        "icon": "👥",
        "accent": "#DB2777",
        "desc": "Active base, repeat behavior, order frequency, tenure, and signup-to-first-order timing.",
    },
    {
        "id": "stores",
        "label": "Store Analytics",
        "icon": "🏪",
        "accent": "#0D9488",
        "desc": "Store footprint, night-enabled capacity, operating costs, and store-level demand.",
    },
    {
        "id": "riders",
        "label": "Rider & Delivery",
        "icon": "🛵",
        "accent": "#EA580C",
        "desc": "Promised vs actual delivery times, on-time rates, rider workload, and delay heatmaps.",
    },
    {
        "id": "experiment",
        "label": "Experiment",
        "icon": "🧪",
        "accent": "#0891B2",
        "desc": "Free-delivery A/B test impact, statistical tests, confidence intervals, and weekly decay.",
    },
    {
        "id": "financial",
        "label": "Financial",
        "icon": "💰",
        "accent": "#059669",
        "desc": "Unit economics, contribution margin waterfall, city profitability, and break-even density.",
    },
    {
        "id": "data_quality",
        "label": "Data Quality",
        "icon": "🛡️",
        "accent": "#475569",
        "desc": "Raw-to-clean audit trail, duplicates, timezone fixes, missing values, and data issues.",
    },
    {
        "id": "ai_assistant",
        "label": "Data Decision Assistant AI",
        "icon": "🤖",
        "accent": "#4F46E5",
        "desc": "Key decision visuals plus a live AI search bar that answers questions from verified data.",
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
    """Shared clean Plotly layout applied across every chart."""
    return dict(
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif", size=12, color=TEXT_PRIMARY),
        paper_bgcolor=CARD_BG,
        plot_bgcolor="#FAFAFC",
        colorway=[accent, "#0D9488", "#F59E0B", "#4F46E5", "#DC2626", "#64748B"],
        height=height,
        margin=dict(l=48, r=24, t=54, b=46),
        title=dict(font=dict(size=14, color=TEXT_PRIMARY), x=0.01, xanchor="left"),
        legend=dict(
            bgcolor="rgba(255,255,255,0.92)",
            bordercolor=BORDER_COLOR,
            borderwidth=1,
            font=dict(size=11),
        ),
        hoverlabel=dict(bgcolor=SIDEBAR_BG, font_color="white", font_size=12, bordercolor=accent),
        xaxis=dict(gridcolor="#E2E8F0", linecolor="#CBD5E1", zeroline=False),
        yaxis=dict(gridcolor="#E2E8F0", linecolor="#CBD5E1", zeroline=True, zerolinecolor="#CBD5E1"),
    )
