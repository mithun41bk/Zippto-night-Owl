"""Page 8: Data Quality (Slate #475569)."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from components import (
    render_chart,
    render_download_csv,
    render_kpi_card,
    render_page_header,
)
from config import PAGE_MAP
from data_loader import load_raw_dq_audit

META = PAGE_MAP["data_quality"]
ACCENT = META["accent"]

DEFS = {
    "Raw-to-Clean Waterfall": "Full reconciliation of data/raw/orders.csv down to unique delivered orders (always reflects full dataset audit).",
    "Exact vs Near Duplicates": "Exact duplicates match every column; near-duplicates share order_id but differ in city spelling or UTC/IST timestamp representation.",
    "UTC Timestamps": "All legacy_pos records end in 'Z' (UTC) and are shifted +05:30 to IST.",
    "Refund Rows (-R)": "Linked 1-to-1 back to original DELIVERED orders; not counted as separate orders.",
}


def render(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict, filters: dict) -> None:
    render_page_header(META, filters, DEFS)
    st.info("Data Quality metrics reflect the **complete raw-to-clean pipeline audit** (global date/city/store filters are not applied to this audit page).")
    dq = load_raw_dq_audit()

    # 6 KPI cards (2 rows of 3)
    r1 = st.columns(3)
    with r1[0]:
        render_kpi_card("Raw Rows", f"{dq['raw_rows']:,}", "data/raw/orders.csv (untouched)", "neutral", ACCENT)
    with r1[1]:
        render_kpi_card("Duplicates Removed", f"{dq['dup_oid']:,}", f"{dq['dup_exact']:,} exact + {dq['dup_near']:,} near-dup", "warn", "#D97706")
    with r1[2]:
        render_kpi_card("Test Orders Removed", f"{dq['test_unique']:,}", f"{dq['test_raw']:,} raw rows (C_TEST_QA)", "neutral", ACCENT)

    r2 = st.columns(3)
    with r2[0]:
        render_kpi_card("UTC Rows Converted", f"{dq['utc_rows']:,}", f"{dq['utc_rows']/dq['raw_rows']*100:.2f}% (legacy_pos → IST)", "warn", "#4F46E5")
    with r2[1]:
        render_kpi_card("Refunds Linked (-R)", f"{dq['refund_rows']:,}", "0 orphan refunds", "good", "#EA580C")
    with r2[2]:
        render_kpi_card("Clean Delivered Orders", f"{dq['delivered_rows']:,}", f"+ {dq['cancelled_rows']:,} cancelled in merged_orders", "good", "#16A34A")

    tab_charts, tab_table = st.tabs(["Charts", "Table"])
    with tab_charts:
        # Exact reconciling waterfall
        assert (dq["raw_rows"] - dq["dup_oid"] - dq["test_unique"] - dq["refund_rows"] - dq["cancelled_rows"]) == dq["delivered_rows"]
        fig_wf = go.Figure(
            go.Waterfall(
                orientation="v",
                measure=["absolute", "relative", "relative", "relative", "relative", "total"],
                x=["Raw Rows", "Duplicate order_id", "Test Orders", "Refund Rows (-R)", "Cancelled", "Delivered Clean"],
                y=[dq["raw_rows"], -dq["dup_oid"], -dq["test_unique"], -dq["refund_rows"], -dq["cancelled_rows"], dq["delivered_rows"]],
                text=[f"{dq['raw_rows']:,}", f"-{dq['dup_oid']:,}", f"-{dq['test_unique']:,}", f"-{dq['refund_rows']:,}", f"-{dq['cancelled_rows']:,}", f"{dq['delivered_rows']:,}"],
                textposition="outside",
                connector=dict(line=dict(color="#CBD5E1")),
                decreasing=dict(marker=dict(color="#DC2626")),
                totals=dict(marker=dict(color="#16A34A")),
            )
        )
        fig_wf.update_layout(title="Raw-to-Clean Row Waterfall (Exact Reconciliation)", yaxis_title="Rows", showlegend=False)
        render_chart(fig_wf, ACCENT, 370)

        c1, c2 = st.columns(2)
        with c1:
            mdf = dq["missing_df"]
            fig_m = go.Figure(
                go.Bar(
                    x=mdf["column"], y=mdf["missing_count"],
                    marker_color=ACCENT,
                    text=[f"{int(c):,} ({p:.1f}%)" for c, p in zip(mdf["missing_count"], mdf["missing_pct"])],
                    textposition="outside",
                )
            )
            fig_m.update_layout(title="Missing Values in Raw orders.csv (Expected Nulls)", yaxis_title="Null Count", yaxis_range=[0, mdf["missing_count"].max() * 1.22])
            render_chart(fig_m, ACCENT, 340)
        with c2:
            fig_d = go.Figure(
                go.Bar(
                    x=["Exact Duplicates", "Near-Duplicates\n(City / UTC-IST)", "Real Order Dups", "Test Order Dups"],
                    y=[dq["dup_exact"], dq["dup_near"], dq["dup_real"], dq["dup_test"]],
                    marker_color=["#475569", "#D97706", "#0D9488", "#94A3B8"],
                    text=[f"{v:,}" for v in [dq["dup_exact"], dq["dup_near"], dq["dup_real"], dq["dup_test"]]],
                    textposition="outside",
                )
            )
            fig_d.update_layout(title="Duplicate Order Breakdown (3,702 Total Removed)", yaxis_title="Duplicate Rows", yaxis_range=[0, dq["dup_real"] * 1.22])
            render_chart(fig_d, ACCENT, 340)

    issues = pd.DataFrame([
        ["High", "UTC/IST mixed timestamps", dq["utc_rows"], "Flips 15,602 Day/Night labels & 171 launch-boundary orders if unfixed.", "Converted legacy_pos trailing 'Z' to Asia/Kolkata (+05:30)."],
        ["High", "Near-duplicate order_id rows", dq["dup_near"], "Missed by naive drop_duplicates(); inflates order counts & GMV.", "Normalized city & time first, then deduplicated by order_id."],
        ["High", "Negative refund rows (-R) +6h lag", dq["refund_rows"], "4,303 flip Day/Night and spill into 2026-11-23 if left separate.", "Stripped -R and linked 1-to-1 to original DELIVERED orders."],
        ["Medium", "City spelling variants", dq["non_canon_cities"], f"{dq['raw_city_variants']} raw variants (BLR, Bombay, Gurgaon, Hyd, trailing spaces).", "Trimmed, lowercased, mapped to 4 canonical names."],
        ["Medium", "QA test orders (is_test=True)", dq["test_raw"], "C_TEST_QA ₹1 orders distort AOV & volume.", "Filtered out all 900 unique test orders (917 raw rows)."],
        ["Low", "Missing promo_code", 280899, "Expected blank when no coupon was used.", "Labeled NO_PROMO for grouping; left raw NaN untouched."],
        ["Low", "Missing delivered_minutes", 18921, "Only on CANCELLED (8,793) and REFUNDED (10,128) rows.", "Kept NaN (never imputed)."],
    ], columns=["Severity", "Issue", "Affected Rows", "Impact", "Fix Applied"])

    with tab_table:
        sev_cls = {"High": "z-badge-high", "Medium": "z-badge-med", "Low": "z-badge-low"}
        rows_html = "".join(
            f"<tr><td style='padding:7px;'><span class='z-badge {sev_cls[r.Severity]}'>{r.Severity}</span></td>"
            f"<td style='padding:7px;'><b>{r.Issue}</b></td>"
            f"<td style='padding:7px;text-align:right'>{r._3:,}</td>"
            f"<td style='padding:7px;'>{r.Impact}</td>"
            f"<td style='padding:7px;'>{r._5}</td></tr>"
            for r in issues.itertuples()
        )
        st.markdown(
            f"""
            <div class="z-card" style="overflow-x:auto;">
                <table style="width:100%; border-collapse:collapse; font-size:0.86rem;">
                    <thead>
                        <tr style="border-bottom:2px solid #E2E8F0; color:#475569;">
                            <th style="text-align:left;padding:7px;">Severity</th>
                            <th style="text-align:left;padding:7px;">Issue</th>
                            <th style="text-align:right;padding:7px;">Affected Rows</th>
                            <th style="text-align:left;padding:7px;">Impact</th>
                            <th style="text-align:left;padding:7px;">Fix Applied</th>
                        </tr>
                    </thead>
                    <tbody>{rows_html}</tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_download_csv(issues, "data_quality_issues.csv", "dq_download_csv")
