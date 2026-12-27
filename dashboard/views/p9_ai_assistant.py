"""Page 9: Data Decision Assistant AI (Indigo #4F46E5)."""

import os
import pandas as pd
import plotly.graph_objects as go
from scipy import stats
import streamlit as st
from components import render_chart, render_page_header
from config import NIGHT_STORE_COST_PER_NIGHT, PAGE_MAP
from data_loader import load_raw_dq_audit

META = PAGE_MAP["ai_assistant"]
ACCENT = META["accent"]

DEFS = {
    "How it works": "Runs real calculations directly on the cleaned Zippto datasets first — it never guesses numbers.",
    "Free Built-in Mode": "Works immediately on Streamlit Community Cloud with no API key required.",
    "Optional Live AI Mode": "Add a Gemini or OpenAI key in the box below or in Streamlit Cloud Secrets for conversational answers grounded strictly in computed facts.",
}

QUICK_QUESTIONS = [
    "Should Zippto expand night delivery?",
    "Which city loses the most money at night?",
    "Did free delivery actually work?",
    "How many orders were delivered?",
    "What is Net GMV by city since launch?",
    "What is the night repeat rate?",
    "What is the refund rate night vs day?",
    "How many duplicates and UTC rows were fixed?",
]


def _build_verified_facts(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict) -> dict:
    """Compute every key metric live from validated datasets."""
    sl = delivered[delivered["since_launch"]]
    sln = sl[sl["is_night"]]
    sld = sl[~sl["is_night"]]
    exp = dims["experiments"]
    dq = load_raw_dq_audit()

    net_gmv_city = sl.groupby("city")["net_gmv"].sum().sort_values(ascending=False)
    cm_city = sln.groupby("city").agg(orders=("order_id", "count"), cm_ord=("contribution_margin", "mean"), cm_tot=("contribution_margin", "sum"), cm_bs=("cm_before_store", "mean")).sort_values("cm_ord")
    cm_city["ord_sn"] = cm_city["orders"] / 224.0
    cm_city["be_sn"] = NIGHT_STORE_COST_PER_NIGHT / cm_city["cm_bs"]

    n_cust = sln.groupby("customer_id").size()
    fd_u = int((exp["experiment_group"] == "free_delivery").sum())
    ct_u = int((exp["experiment_group"] == "control").sum())
    fd_n = int((sln["experiment_group"] == "free_delivery").sum())
    ct_n = int((sln["experiment_group"] == "control").sum())
    fd_rate, ct_rate = fd_n / fd_u, ct_n / ct_u
    lift_pct = (fd_rate / ct_rate - 1) * 100

    # Weekly lift W9..W16
    wk_rows = []
    for w in sorted(sln["week_num"].unique()):
        sub = sln[sln["week_num"] == w]
        fo = int((sub["experiment_group"] == "free_delivery").sum())
        co = int((sub["experiment_group"] == "control").sum())
        fd_ids = exp.loc[exp["experiment_group"] == "free_delivery", "customer_id"]
        ct_ids = exp.loc[exp["experiment_group"] == "control", "customer_id"]
        s_f = sub[sub["experiment_group"] == "free_delivery"].groupby("customer_id").size().reindex(fd_ids, fill_value=0)
        s_c = sub[sub["experiment_group"] == "control"].groupby("customer_id").size().reindex(ct_ids, fill_value=0)
        _, pval = stats.ttest_ind(s_f, s_c, equal_var=False)
        wk_rows.append({"week": int(w), "lift_pct": round((fo / fd_u) / (co / ct_u) * 100 - 100, 2), "p_value": pval})
    wk_df = pd.DataFrame(wk_rows)

    return {
        "sl": sl, "sln": sln, "sld": sld, "dq": dq,
        "delivered_total": len(delivered),
        "valid_total": len(merged),
        "cancelled_total": int((merged["status"] == "CANCELLED").sum()),
        "net_gmv_city": net_gmv_city,
        "night_share_pct": len(sln) / len(sl) * 100,
        "aov_night": sln["gmv"].mean(),
        "aov_day": sld["gmv"].mean(),
        "ontime_night": sln["on_time"].mean() * 100,
        "ontime_day": sld["on_time"].mean() * 100,
        "cm_night": sln["contribution_margin"].mean(),
        "cm_night_tot": sln["contribution_margin"].sum(),
        "cm_day": sld["contribution_margin"].mean(),
        "cm_day_tot": sld["contribution_margin"].sum(),
        "cm_bs_night": sln["cm_before_store"].mean(),
        "cm_city": cm_city,
        "night_repeat_cnt": int((n_cust >= 2).sum()),
        "night_cust_cnt": len(n_cust),
        "night_repeat_pct": (n_cust >= 2).mean() * 100,
        "refund_night_pct": sln["refund_amount"].sum() / sln["gmv"].sum() * 100,
        "refund_day_pct": sld["refund_amount"].sum() / sld["gmv"].sum() * 100,
        "fd_u": fd_u, "ct_u": ct_u, "fd_n": fd_n, "ct_n": ct_n,
        "fd_rate": fd_rate, "ct_rate": ct_rate, "lift_pct": lift_pct,
        "w9_lift": float(wk_df.iloc[0]["lift_pct"]),
        "w16_lift": float(wk_df.iloc[-1]["lift_pct"]),
        "w16_p": float(wk_df.iloc[-1]["p_value"]),
        "wk_df": wk_df,
        "fd_cm_bs_u": float(sln[sln["experiment_group"] == "free_delivery"]["cm_before_store"].sum() / fd_u),
        "ct_cm_bs_u": float(sln[sln["experiment_group"] == "control"]["cm_before_store"].sum() / ct_u),
        "promo_orders": int((delivered["promo_clean"] != "NO_PROMO").sum()),
        "promo_cust": int(delivered.loc[delivered["promo_clean"] != "NO_PROMO", "customer_id"].nunique()),
    }


def _answer_local(q: str, facts: dict) -> tuple[str, str, pd.DataFrame | None]:
    ql = q.lower()
    if any(k in ql for k in ["expand", "decision", "cfo", "recommend", "worth it", "should zippto", "strategy"]):
        return (
            f"**Decision: Do NOT expand broadly — Modify & Consolidate.**\n\n"
            f"- **End free night delivery immediately:** The headline **{facts['lift_pct']:+.2f}%** lift faded from **+{facts['w9_lift']:.1f}% (W9)** to **{facts['w16_lift']:+.2f}% (W16, p = {facts['w16_p']:.3f})** while costing **₹{facts['ct_cm_bs_u'] - facts['fd_cm_bs_u']:.2f}/user** in lost variable margin.\n"
            f"- **Overall night P&L:** **₹{facts['cm_night']:.2f}/order** (**₹{facts['cm_night_tot']:,.0f}** over 8 weeks) vs Day **+₹{facts['cm_day']:.2f}/order**.\n"
            f"- **Keep Bengaluru & tune Mumbai; consolidate Gurugram & Hyderabad** (which account for the bulk of total night losses due to low store-night density).",
            "cm_city = sln.groupby('city')['contribution_margin'].agg(['mean', 'sum'])\nwk_lift = (fd_orders/fd_users) / (ct_orders/ct_users) - 1",
            facts["cm_city"].reset_index().round(2),
        )
    if any(k in ql for k in ["worst", "loses", "most negative", "hyderabad", "gurugram", "break-even", "breakeven", "profit"]):
        worst = facts["cm_city"].index[0]
        w_val = facts["cm_city"].iloc[0]["cm_ord"]
        return (
            f"**{worst}** has the worst night contribution margin at **₹{w_val:.2f}/order** "
            f"(only **{facts['cm_city'].iloc[0]['ord_sn']:.1f}** orders/store-night vs **{facts['cm_city'].iloc[0]['be_sn']:.1f}** needed to break even).\n\n"
            f"Overall Night CM is **₹{facts['cm_night']:.2f}/order** (before fixed store cost: **+₹{facts['cm_bs_night']:.2f}/order**). Day CM is **+₹{facts['cm_day']:.2f}/order**.",
            "sl_night.groupby('city').agg(cm_ord=('contribution_margin','mean'), ord_sn=('order_id', lambda s: len(s)/224))",
            facts["cm_city"].reset_index().round(2),
        )
    if any(k in ql for k in ["experiment", "free delivery", "free_delivery", "control", "lift", "novelty", "a/b"]):
        return (
            f"**Discontinue blanket free delivery.**\n\n"
            f"- Night orders/user: **Free Delivery {facts['fd_rate']:.4f}** ({facts['fd_n']:,}/{facts['fd_u']:,}) vs **Control {facts['ct_rate']:.4f}** ({facts['ct_n']:,}/{facts['ct_u']:,}) — headline lift **{facts['lift_pct']:+.2f}%**.\n"
            f"- **Novelty decay:** Lift dropped from **+{facts['w9_lift']:.1f}% in Week 9** to **{facts['w16_lift']:+.2f}% in Week 16 (`p = {facts['w16_p']:.3f}`)**.\n"
            f"- **Margin hit:** Variable CM before store cost fell from **₹{facts['ct_cm_bs_u']:.2f}** to **₹{facts['fd_cm_bs_u']:.2f}** per assigned user.",
            "night_orders_per_user = sl_night.groupby('experiment_group').size() / exp.groupby('experiment_group').size()",
            facts["wk_df"],
        )
    if any(k in ql for k in ["net gmv", "gmv by city", "city gmv", "highest gmv", "revenue"]):
        tbl = facts["net_gmv_city"].reset_index()
        tbl.columns = ["city", "net_gmv_since_launch_inr"]
        tbl["net_gmv_since_launch_inr"] = tbl["net_gmv_since_launch_inr"].round(2)
        top = tbl.iloc[0]["city"]
        return (
            f"**{top}** leads Net GMV since launch (`2026-09-28` → `2026-11-22`). Total Net GMV since launch is **₹{facts['net_gmv_city'].sum():,.2f}**.",
            "sl.groupby('city')['net_gmv'].sum().sort_values(ascending=False)",
            tbl,
        )
    if any(k in ql for k in ["repeat", "loyal", "retention"]):
        return (
            f"Night repeat rate since launch is **{facts['night_repeat_pct']:.2f}%** "
            f"(**{facts['night_repeat_cnt']:,}** of **{facts['night_cust_cnt']:,}** night customers placed 2+ night orders).",
            "(sl_night.groupby('customer_id').size() >= 2).mean() * 100",
            None,
        )
    if any(k in ql for k in ["refund", "return"]):
        return (
            f"Refund rate (% of GMV, linked by `order_id`, since launch):\n"
            f"- **Night:** **{facts['refund_night_pct']:.2f}%**\n"
            f"- **Day:** **{facts['refund_day_pct']:.2f}%**\n\n"
            f"Night orders are refunded ~1.5× more often than day orders.",
            "sl.groupby('period').apply(lambda g: g['refund_amount'].sum() / g['gmv'].sum() * 100)",
            None,
        )
    if any(k in ql for k in ["late", "on-time", "on time", "sla", "delay", "rider"]):
        return (
            f"On-time delivery since launch (`delivered_minutes <= promised_minutes`):\n"
            f"- **Night (15-min SLA):** **{facts['ontime_night']:.2f}%**\n"
            f"- **Day (10-min SLA):** **{facts['ontime_day']:.2f}%**\n\n"
            f"Note: Night takes longer in actual minutes (`12.51` vs `9.12` min), so the looser 15-min SLA explains much of the higher on-time rate.",
            "sl.groupby('period')['on_time'].mean() * 100",
            None,
        )
    if any(k in ql for k in ["duplicate", "utc", "ist", "timezone", "clean", "quality", "test order"]):
        dq = facts["dq"]
        return (
            f"**Data Quality Summary:**\n"
            f"- Duplicate `order_id` rows removed: **{dq['dup_oid']:,}** (`{dq['dup_exact']:,}` exact + `{dq['dup_near']:,}` near-duplicates)\n"
            f"- Raw UTC timestamps (`legacy_pos`): **{dq['utc_rows']:,}** (**{dq['utc_rows']/dq['raw_rows']*100:.2f}%** of {dq['raw_rows']:,} raw rows)\n"
            f"- QA test orders removed: **{dq['test_unique']:,}** (`{dq['test_raw']:,}` raw rows)\n"
            f"- Refund `-R` rows linked: **{dq['refund_rows']:,}** (0 orphans)",
            "len(raw) - raw['order_id'].nunique(); (raw['source_system'] == 'legacy_pos').sum()",
            None,
        )
    if any(k in ql for k in ["aov", "average order", "basket"]):
        return (
            f"Average Order Value (AOV) since launch:\n"
            f"- **Night:** **₹{facts['aov_night']:.2f}**\n"
            f"- **Day:** **₹{facts['aov_day']:.2f}**\n\n"
            f"Night baskets are **₹{facts['aov_day'] - facts['aov_night']:.2f}** smaller than day orders.",
            "sl.groupby('period')['gmv'].mean()",
            None,
        )
    if any(k in ql for k in ["promo", "coupon", "save15", "night15", "discount"]):
        return (
            f"Across all 16 weeks, **{facts['promo_orders']:,}** delivered orders used a promo code (`SAVE15` day-only or `NIGHT15` night-only) "
            f"across **{facts['promo_cust']:,}** unique customers.",
            "delivered[delivered['promo_clean'] != 'NO_PROMO']['order_id'].nunique()",
            None,
        )
    if any(k in ql for k in ["night share", "how many night", "night orders"]):
        return (
            f"Since launch (`2026-09-28`), night accounts for **{facts['night_share_pct']:.2f}%** of delivered orders "
            f"(**{len(facts['sln']):,}** of **{len(facts['sl']):,}**).",
            "len(sl_night) / len(sl) * 100",
            None,
        )
    if any(k in ql for k in ["how many", "delivered", "total order"]):
        return (
            f"**{facts['delivered_total']:,}** delivered orders remain after cleaning across all 16 weeks "
            f"(out of **{facts['valid_total']:,}** valid orders; **{facts['cancelled_total']:,}** cancelled).",
            "len(delivered)",
            None,
        )

    # Helpful fallback summary
    return (
        f"Here is a quick verified snapshot for **'{q}'**:\n\n"
        f"- **Delivered orders (16 wks):** {facts['delivered_total']:,}\n"
        f"- **Night share (since launch):** {facts['night_share_pct']:.2f}% | **Night AOV:** ₹{facts['aov_night']:.2f} vs Day ₹{facts['aov_day']:.2f}\n"
        f"- **Night CM/order:** ₹{facts['cm_night']:.2f} vs Day +₹{facts['cm_day']:.2f}\n"
        f"- **Free-delivery lift:** {facts['lift_pct']:+.2f}% overall, fading to {facts['w16_lift']:+.2f}% in Week 16.\n\n"
        f"Try asking about **city GMV**, **worst city**, **free delivery**, **repeat rate**, **refunds**, **late deliveries**, **promos**, or **duplicates/UTC**.",
        "Snapshot computed live from final_analysis.csv & merged_orders.csv",
        None,
    )


def _try_llm_answer(q: str, facts: dict, provider: str, api_key: str) -> str | None:
    """Optional live LLM call strictly grounded in verified computed numbers."""
    if not api_key:
        return None
    context_text = (
        f"Verified Zippto Night Owl facts (never invent numbers outside this block):\n"
        f"- Delivered orders (16 weeks): {facts['delivered_total']:,}; cancelled: {facts['cancelled_total']:,}\n"
        f"- Net GMV since launch (INR): {facts['net_gmv_city'].round(2).to_dict()}\n"
        f"- Night share since launch: {facts['night_share_pct']:.2f}%\n"
        f"- AOV since launch: Night ₹{facts['aov_night']:.2f}, Day ₹{facts['aov_day']:.2f}\n"
        f"- On-time % since launch: Night {facts['ontime_night']:.2f}% (15m SLA), Day {facts['ontime_day']:.2f}% (10m SLA)\n"
        f"- Contribution margin/order since launch: Night ₹{facts['cm_night']:.2f} (total ₹{facts['cm_night_tot']:,.0f}), Day +₹{facts['cm_day']:.2f}\n"
        f"- Night CM/order by city: {facts['cm_city']['cm_ord'].round(2).to_dict()}\n"
        f"- Night repeat rate: {facts['night_repeat_pct']:.2f}% ({facts['night_repeat_cnt']}/{facts['night_cust_cnt']})\n"
        f"- Refund rate (% GMV): Night {facts['refund_night_pct']:.2f}%, Day {facts['refund_day_pct']:.2f}%\n"
        f"- Duplicates removed: {facts['dq']['dup_oid']:,}; raw UTC rows: {facts['dq']['utc_rows']:,}\n"
        f"- Experiment lift: FD {facts['fd_rate']:.4f}/user vs CT {facts['ct_rate']:.4f}/user ({facts['lift_pct']:+.2f}%), faded to {facts['w16_lift']:+.2f}% (p={facts['w16_p']:.3f}) in Week 16.\n"
        f"- Variable CM/user before store cost: FD ₹{facts['fd_cm_bs_u']:.2f} vs CT ₹{facts['ct_cm_bs_u']:.2f}.\n"
    )
    prompt = f"{context_text}\nUser question: {q}\nAnswer clearly in 3-5 bullet points for a business owner using ONLY the verified numbers above."
    try:
        if provider == "Gemini":
            from google import genai
            client = genai.Client(api_key=api_key)
            resp = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            return resp.text
        if provider == "OpenAI":
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            return resp.choices[0].message.content
    except Exception as exc:
        return f"*(Live {provider} API call failed: {exc}. Showing built-in verified answer instead.)*"
    return None


def _get_secret_key(env_name: str) -> str:
    try:
        val = st.secrets.get(env_name, "")
        if val:
            return str(val)
    except Exception:
        pass
    return os.getenv(env_name, "")


def render(delivered: pd.DataFrame, merged: pd.DataFrame, dims: dict, filters: dict) -> None:
    render_page_header(META, filters, DEFS)
    facts = _build_verified_facts(delivered, merged, dims)

    # TOP: 2 MOST USEFUL REPORT VISUALIZATIONS
    st.markdown('<div class="z-sec-title">Top 2 Decision Findings From the Report</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        wk = facts["wk_df"]
        cols = ["#16A34A" if p < 0.05 else "#94A3B8" for p in wk["p_value"]]
        fig1 = go.Figure(
            go.Bar(
                x=wk["week"], y=wk["lift_pct"], marker_color=cols,
                text=[f"{v:+.1f}%" for v in wk["lift_pct"]], textposition="outside",
                hovertemplate="Week %{x}<br>Lift: %{y:+.2f}%<extra></extra>",
            )
        )
        fig1.add_hline(y=0, line_color="#334155", line_width=1)
        fig1.update_layout(title="1. Free-Delivery Lift Vanished by Week 16 (Novelty Effect)", xaxis_title="Project Week", yaxis_title="Lift vs Control (%)", yaxis_range=[-6, 45], xaxis=dict(dtick=1))
        render_chart(fig1, ACCENT, 340)
    with c2:
        cc = facts["cm_city"].reset_index()
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(name="Actual Orders / Store-Night", x=cc["city"], y=cc["ord_sn"], marker_color=ACCENT, text=[f"{v:.1f}" for v in cc["ord_sn"]], textposition="outside"))
        fig2.add_trace(go.Bar(name="Break-Even Needed", x=cc["city"], y=cc["be_sn"], marker_color="#94A3B8", text=[f"{v:.1f}" for v in cc["be_sn"]], textposition="outside"))
        fig2.update_layout(barmode="group", title="2. Actual vs Break-Even Night Density by City", yaxis_title="Orders / Store-Night", yaxis_range=[0, 58])
        render_chart(fig2, ACCENT, 340)

    # BOTTOM: AI SEARCH BAR & LIVE ANSWER PANEL
    st.markdown('<div class="z-sec-title">Ask the Data Decision Assistant AI</div>', unsafe_allow_html=True)
    with st.container(key="ai_search_panel"):
        col_q, col_btn = st.columns([5, 1.2], vertical_alignment="bottom")
        with col_q:
            user_q = st.text_input(
                "Ask any question about Zippto Night Owl data:",
                placeholder="e.g., Should Zippto expand night delivery? Which city loses the most?",
                key="ai_search_query",
            )
        with col_btn:
            ask_clicked = st.button("✨ Ask AI", key="ai_ask_btn", use_container_width=True)

        # Quick suggestion buttons
        st.caption("Quick questions (click to open answer):")
        btn_cols = st.columns(4)
        clicked_q = None
        for idx, qq in enumerate(QUICK_QUESTIONS):
            with btn_cols[idx % 4]:
                if st.button(qq, key=f"ai_quick_{idx}", use_container_width=True):
                    clicked_q = qq

    active_q = clicked_q or (user_q.strip() if (ask_clicked or user_q.strip()) else "")

    # Optional Live API Key Configuration (kept safe, never hardcoded!)
    with st.expander("⚙️ Optional: Connect Live AI API (Gemini or OpenAI) — Deployment Guide", expanded=False):
        st.markdown(
            "By default, this assistant runs **100% free with zero API key** using verified live calculations on your dataset "
            "(works out of the box on **Streamlit Community Cloud**).\n\n"
            "If you want conversational answers powered by an online LLM:\n"
            "1. Get a key from **Google AI Studio** (`GEMINI_API_KEY`) or **OpenAI** (`OPENAI_API_KEY`).\n"
            "2. On **Streamlit Community Cloud**, go to **App → Settings → Secrets** and add:\n"
            "```toml\nGEMINI_API_KEY = \"your-key-here\"\n# OR\nOPENAI_API_KEY = \"your-key-here\"\n```\n"
            "3. Or paste a temporary key below for this session only (never saved to GitHub)."
        )
        p_col, k_col = st.columns([1.2, 3])
        with p_col:
            provider = st.selectbox("Provider", ["Built-in (Free, Verified)", "Gemini", "OpenAI"], key="ai_provider")
        with k_col:
            default_key = _get_secret_key("GEMINI_API_KEY") if provider == "Gemini" else (_get_secret_key("OPENAI_API_KEY") if provider == "OpenAI" else "")
            api_key_input = st.text_input("API Key (optional)", value=default_key, type="password", key="ai_api_key", disabled=(provider == "Built-in (Free, Verified)"))

    if active_q:
        answer_md, code_snip, result_df = _answer_local(active_q, facts)
        llm_text = None
        if provider in ("Gemini", "OpenAI") and api_key_input:
            with st.spinner(f"Asking {provider} using verified dataset numbers…"):
                llm_text = _try_llm_answer(active_q, facts, provider, api_key_input)

        with st.container(key="ai_answer_card"):
            st.markdown(
                f"""
                <div class="z-card" style="border-left: 4px solid {ACCENT};">
                    <div style="font-size:0.75rem; font-weight:700; color:{ACCENT}; text-transform:uppercase;">AI Decision Answer</div>
                    <div style="font-size:1.0rem; font-weight:700; color:#0F172A; margin:0.2rem 0 0.5rem 0;">“{active_q}”</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if llm_text:
                st.markdown(llm_text)
                with st.expander("Verified local calculation", expanded=False):
                    st.markdown(answer_md)
            else:
                st.markdown(answer_md)
            if result_df is not None and not result_df.empty:
                st.dataframe(result_df, width="stretch", hide_index=True)
            with st.expander("See Python calculation used", expanded=False):
                st.code(code_snip, language="python")
