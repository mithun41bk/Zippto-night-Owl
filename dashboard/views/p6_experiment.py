"""Page 6: Experiment — Free Delivery A/B Test (Cyan #0891B2)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from scipy import stats
import streamlit as st
from components import (
    render_chart,
    render_download_csv,
    render_empty_state,
    render_kpi_card,
    render_page_header,
)
from config import PAGE_MAP, SEMANTIC
from data_loader import apply_filters, filters_are_active

META = PAGE_MAP["experiment"]
ACCENT = META["accent"]

DEFS = {
    "Control vs Free Delivery": "Customers assigned on 2026-09-28 to ₹25 night delivery fee (control) vs ₹0 night fee (free_delivery).",
    "Denominator": "All assigned customers (Intention-to-Treat) are used to prevent selection bias.",
    "Novelty Effect": "Temporary spike in orders that fades as customers get used to the offer.",
    "Statistical Scope": "Full-sample p-values and CIs come from all 42,000 assigned users post-launch (2026-09-28 → 2026-11-22). Filtered subsets show descriptive metrics only.",
}


def _compute_full_sample_tests(delivered: pd.DataFrame, experiments: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    post = delivered[delivered["since_launch"]]
    post_n = post[post["is_night"]]

    tot_u = post.groupby("customer_id").agg(total_orders=("order_id", "count"), total_gmv=("gmv", "sum"), total_cm_bs=("cm_before_store", "sum"))
    ngt_u = post_n.groupby("customer_id").agg(night_orders=("order_id", "count"), night_gmv=("gmv", "sum"), night_cm_bs=("cm_before_store", "sum"))
    u = experiments.merge(tot_u, on="customer_id", how="left").merge(ngt_u, on="customer_id", how="left").fillna(0)
    u["conv_any"] = (u["total_orders"] > 0).astype(int)
    u["conv_night"] = (u["night_orders"] > 0).astype(int)
    u["repeat_night"] = (u["night_orders"] >= 2).astype(int)

    fd = u[u["experiment_group"] == "free_delivery"]
    ct = u[u["experiment_group"] == "control"]

    rows = []
    # Proportion tests (Chi-square)
    for label, col in [("Night Conversion %", "conv_night"), ("Night Repeat % (all users)", "repeat_night"), ("Overall Conversion %", "conv_any")]:
        p_fd, p_ct = fd[col].mean(), ct[col].mean()
        diff = (p_fd - p_ct) * 100
        se = np.sqrt(p_fd * (1 - p_fd) / len(fd) + p_ct * (1 - p_ct) / len(ct)) * 100
        _, pval, _, _ = stats.chi2_contingency(pd.crosstab(u["experiment_group"], u[col]))
        rel = (p_fd / p_ct - 1) * 100
        se_rel = (se / (p_ct * 100)) * 100
        rows.append({
            "metric": label, "test": "Chi-square",
            "control": round(p_ct * 100, 2), "free_delivery": round(p_fd * 100, 2),
            "abs_diff": round(diff, 2), "rel_lift_pct": round(rel, 2),
            "ci_low_pct": round(rel - 1.96 * se_rel, 2), "ci_high_pct": round(rel + 1.96 * se_rel, 2),
            "p_value": pval, "status": "Significant" if pval < 0.05 else "Not significant",
        })

    # Mean tests (Welch t-test)
    for label, col in [
        ("Night Orders / User", "night_orders"),
        ("Night GMV / User (₹)", "night_gmv"),
        ("Night CM* / User (₹)", "night_cm_bs"),
        ("Total Orders / User", "total_orders"),
        ("Total CM* / User (₹)", "total_cm_bs"),
    ]:
        a, b = fd[col], ct[col]
        diff = a.mean() - b.mean()
        se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
        _, pval = stats.ttest_ind(a, b, equal_var=False)
        rel = (a.mean() / b.mean() - 1) * 100
        se_rel = (se / b.mean()) * 100
        rows.append({
            "metric": label, "test": "Welch t-test",
            "control": round(b.mean(), 3), "free_delivery": round(a.mean(), 3),
            "abs_diff": round(diff, 3), "rel_lift_pct": round(rel, 2),
            "ci_low_pct": round(rel - 1.96 * se_rel, 2), "ci_high_pct": round(rel + 1.96 * se_rel, 2),
            "p_value": pval, "status": "Significant" if pval < 0.05 else "Not significant",
        })

    # Weekly novelty curve
    wk_rows = []
    for w in sorted(post_n["week_num"].unique()):
        sub = post_n[post_n["week_num"] == w]
        fd_o = int((sub["experiment_group"] == "free_delivery").sum())
        ct_o = int((sub["experiment_group"] == "control").sum())
        fd_r, ct_r = fd_o / len(fd), ct_o / len(ct)
        s_fd = sub[sub["experiment_group"] == "free_delivery"].groupby("customer_id").size().reindex(fd["customer_id"], fill_value=0)
        s_ct = sub[sub["experiment_group"] == "control"].groupby("customer_id").size().reindex(ct["customer_id"], fill_value=0)
        _, pval = stats.ttest_ind(s_fd, s_ct, equal_var=False)
        wk_rows.append({"week": int(w), "control_orders": ct_o, "fd_orders": fd_o, "lift_pct": round((fd_r / ct_r - 1) * 100, 2), "p_value": pval})

    return pd.DataFrame(rows), pd.DataFrame(wk_rows), u


def render(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict, filters: dict) -> None:
    render_page_header(META, filters, DEFS)
    experiments = dims["experiments"]

    # Always compute full-sample RCT tests (never fake filtered-subset p-values!)
    tests_df, wk_df, full_u = _compute_full_sample_tests(delivered, experiments)
    filtered_active = filters_are_active(filters)

    if filtered_active:
        st.warning(
            "Filters are active. The **p-values, 95% confidence intervals, and Significant / Not significant badges** below "
            "apply strictly to the **full randomized experiment sample (42,000 users, 2026-09-28 → 2026-11-22)** — "
            "not to your filtered subset."
        )

    fd_full = full_u[full_u["experiment_group"] == "free_delivery"]
    ct_full = full_u[full_u["experiment_group"] == "control"]

    # Metric cards: Free Delivery vs Control (full RCT sample)
    c_top = st.columns(4)
    with c_top[0]:
        render_kpi_card("Free Delivery Users", f"{len(fd_full):,}", f"{len(fd_full)/len(full_u)*100:.2f}% of assigned", "neutral", SEMANTIC["Free Delivery"])
    with c_top[1]:
        render_kpi_card("Control Users", f"{len(ct_full):,}", f"{len(ct_full)/len(full_u)*100:.2f}% of assigned", "neutral", SEMANTIC["Control"])
    with c_top[2]:
        lift = (fd_full["night_orders"].mean() / ct_full["night_orders"].mean() - 1) * 100
        render_kpi_card("Headline Night Lift", f"{lift:+.2f}%", f"{fd_full['night_orders'].mean():.4f} vs {ct_full['night_orders'].mean():.4f} / user", "good", ACCENT)
    with c_top[3]:
        cm_diff = fd_full["night_cm_bs"].mean() - ct_full["night_cm_bs"].mean()
        render_kpi_card("Night CM* Impact / User", f"₹{cm_diff:+.2f}", "Before fixed store cost", "bad", "#DC2626")

    # Optional descriptive subset readout when filters are active
    if filtered_active:
        d_sub = apply_filters(delivered, filters, include_status=False)
        if d_sub.empty:
            render_empty_state("exp")
            return
        sub_grp = d_sub.groupby("experiment_group", as_index=False).agg(orders=("order_id", "count"), gmv=("gmv", "sum"), aov=("gmv", "mean")).round(2)
        st.caption("**Descriptive filtered subset only (no p-values shown):**")
        st.dataframe(sub_grp, width="stretch", hide_index=True)

    tab_charts, tab_table = st.tabs(["Charts", "Table"])
    with tab_charts:
        # Row 1: Grouped bars + 95% CI plot
        c1, c2 = st.columns(2)
        with c1:
            g_sub = tests_df[tests_df["metric"].isin(["Night Orders / User", "Night Conversion %", "Night Repeat % (all users)"])]
            fig_g = go.Figure()
            fig_g.add_trace(go.Bar(name="Control (₹25 fee)", x=["Orders / user", "Night conv (%)", "Night repeat (%)"], y=g_sub["control"], marker_color=SEMANTIC["Control"], text=[f"{v:.2f}" for v in g_sub["control"]], textposition="outside"))
            fig_g.add_trace(go.Bar(name="Free Delivery (₹0)", x=["Orders / user", "Night conv (%)", "Night repeat (%)"], y=g_sub["free_delivery"], marker_color=SEMANTIC["Free Delivery"], text=[f"{v:.2f}" for v in g_sub["free_delivery"]], textposition="outside"))
            fig_g.update_layout(barmode="group", title="Full-Sample Key Metrics: Control vs Free Delivery", yaxis_title="Value")
            render_chart(fig_g, ACCENT, 350)
        with c2:
            fig_ci = go.Figure()
            for _, row in tests_df.iterrows():
                color = "#16A34A" if (row["status"] == "Significant" and row["rel_lift_pct"] > 0) else ("#DC2626" if row["status"] == "Significant" else "#94A3B8")
                fig_ci.add_trace(
                    go.Scatter(
                        x=[row["ci_low_pct"], row["ci_high_pct"]],
                        y=[row["metric"], row["metric"]],
                        mode="lines", line=dict(color=color, width=3.5),
                        showlegend=False, hoverinfo="skip",
                    )
                )
                fig_ci.add_trace(
                    go.Scatter(
                        x=[row["rel_lift_pct"]], y=[row["metric"]],
                        mode="markers", marker=dict(size=10, color=color),
                        showlegend=False,
                        hovertemplate=f"{row['metric']}<br>Lift: {row['rel_lift_pct']:+.2f}%<br>95% CI: [{row['ci_low_pct']:+.2f}%, {row['ci_high_pct']:+.2f}%]<br>p = {row['p_value']:.2e}<extra></extra>",
                    )
                )
            fig_ci.add_vline(x=0, line_dash="dash", line_color="#334155", line_width=1.2)
            fig_ci.update_layout(title="95% Confidence Intervals (% Relative Lift, Full Sample)", xaxis_title="Relative Lift vs Control (%)", yaxis_title="")
            render_chart(fig_ci, ACCENT, 350)

        # Row 2: Weekly novelty decay
        fig_wk = go.Figure()
        bar_cols = ["#16A34A" if p < 0.05 else "#94A3B8" for p in wk_df["p_value"]]
        fig_wk.add_trace(
            go.Bar(
                x=wk_df["week"], y=wk_df["lift_pct"], marker_color=bar_cols,
                text=[f"{v:+.1f}%" for v in wk_df["lift_pct"]], textposition="outside",
                hovertemplate="Week %{x}<br>Lift: %{y:+.2f}%<extra></extra>",
            )
        )
        fig_wk.add_hline(y=0, line_color="#334155", line_width=1)
        fig_wk.update_layout(title="Weekly Night Order Lift Decay (Green = Significant, Grey = Not Significant)", xaxis_title="Project Week", yaxis_title="Lift (%)", yaxis_range=[-6, 45], xaxis=dict(dtick=1))
        render_chart(fig_wk, ACCENT, 340)

    with tab_table:
        # Styled HTML badges table for Significant / Not significant
        rows_html = ""
        for _, r in tests_df.iterrows():
            badge = '<span class="z-badge z-badge-sig">Significant</span>' if r["status"] == "Significant" else '<span class="z-badge z-badge-ns">Not significant</span>'
            p_str = f"{r['p_value']:.2e}" if r["p_value"] < 0.001 else f"{r['p_value']:.4f}"
            rows_html += (
                f"<tr><td><b>{r['metric']}</b></td><td>{r['test']}</td>"
                f"<td style='text-align:right'>{r['control']}</td>"
                f"<td style='text-align:right'>{r['free_delivery']}</td>"
                f"<td style='text-align:right'>{r['rel_lift_pct']:+.2f}%</td>"
                f"<td style='text-align:right'>[{r['ci_low_pct']:+.2f}%, {r['ci_high_pct']:+.2f}%]</td>"
                f"<td style='text-align:right'>{p_str}</td>"
                f"<td style='text-align:center'>{badge}</td></tr>"
            )
        st.markdown(
            f"""
            <div class="z-card" style="overflow-x:auto;">
                <div style="font-size:0.78rem;color:#64748B;margin-bottom:0.5rem;">Scope: Full randomized sample (n = 42,000 assigned users, Weeks 9–16). *CM before fixed store cost.</div>
                <table style="width:100%; border-collapse:collapse; font-size:0.86rem;">
                    <thead>
                        <tr style="border-bottom:2px solid #E2E8F0; color:#475569;">
                            <th style="text-align:left;padding:6px;">Metric</th>
                            <th style="text-align:left;padding:6px;">Test</th>
                            <th style="text-align:right;padding:6px;">Control</th>
                            <th style="text-align:right;padding:6px;">Free Delivery</th>
                            <th style="text-align:right;padding:6px;">Lift</th>
                            <th style="text-align:right;padding:6px;">95% CI</th>
                            <th style="text-align:right;padding:6px;">p-value</th>
                            <th style="text-align:center;padding:6px;">Result</th>
                        </tr>
                    </thead>
                    <tbody>{rows_html}</tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_download_csv(tests_df, "experiment_statistical_results.csv", "exp_download_csv")
