# Zippto Night Owl

**Should Zippto expand its night-time delivery operations (12:00 AM–4:00 AM IST)?**

This project analyzes 16 weeks of order activity (3 August – 22 November 2026, IST) across 4 cities, 28 stores, 240 riders, and 42,000 customers to evaluate data quality, customer demand, delivery reliability, unit economics, and the free-delivery A/B experiment.

> **Recommendation: Do not expand broadly — modify and consolidate.**
> Night demand is sticky (**85.72%** repeat rate), but night operations currently lose **₹21.52 per order** (**−₹6.32 L** over 8 weeks) because of fixed night store costs (**₹2,300/store-night**) in low-density cities and a blanket free-delivery offer whose lift faded from **+36.57% in Week 9** to **−0.03% in Week 16 (p = 0.994)**.

---

## Live Dashboard

- **App entrypoint:** `dashboard/app.py` (Streamlit + Plotly, 9 interactive pages)
- **GitHub repo:** https://github.com/mithun41bk/Zippto-night-Owl
- **Deploy / Open on Streamlit Community Cloud:** https://share.streamlit.io (select repo `mithun41bk/Zippto-night-Owl`, branch `main`, main file `dashboard/app.py`)

### Dashboard Pages
1. **Executive Overview** — 8 core KPIs, weekly orders & GMV trends, city GMV, Day vs Night comparison, order status breakdown, and decision summary.
2. **Order Analytics** — City demand, hour × weekday heatmap, Daily/Weekly trend toggle, AOV, and promo code usage (`NO_PROMO`, `SAVE15`, `NIGHT15`).
3. **Customer Analytics** — City distribution, new vs repeat share, order frequency, tenure, and signup-to-first-order timing.
4. **Store Analytics** — Store footprint, night-enabled capacity, operating costs per order, and Day vs Night store demand.
5. **Rider & Delivery** — Promised vs actual delivery times, on-time rates, hourly delays, rider workload, and store delay heatmaps.
6. **Experiment** — Free Delivery vs Control evaluation, statistical tests (Chi-square & Welch t-test), 95% confidence intervals, and weekly novelty decay (with clear scope warning when sidebar filters are active).
7. **Financial** — Unit economics, contribution margin waterfall, city profitability, night store cost allocation, and break-even density.
8. **Data Quality** — Raw-to-clean audit trail, duplicate breakdown, missing values, timezone conversion impact, and severity-tagged issues table.
9. **Data Decision Assistant AI** — Top 2 decision charts plus a live search bar that answers questions from verified calculations (works 100% free with no API key; optional Gemini or OpenAI API key supported via Secrets).

---

## Key Answers (12 Business Questions)

All timestamps are normalized to `Asia/Kolkata` (IST). **Night** = `00:00–03:59 IST`. **Since launch** = on or after `2026-09-28 00:00 IST` (56 operating nights, 896 store-nights). Test orders and duplicate `order_id` rows are removed; refunds (`-R` rows) are linked back to their original orders.

| # | Question | Verified Result |
|---:|---|---|
| 1 | Delivered orders after cleaning (all 16 weeks) | **316,981** |
| 2 | Net GMV by city since launch (ranked) | 1. **Bengaluru** ₹32,123,772 · 2. **Mumbai** ₹29,164,027 · 3. **Gurugram** ₹17,017,373 · 4. **Hyderabad** ₹16,815,853 |
| 3 | Night share of orders since launch | **16.89%** (29,343 / 173,726) |
| 4 | AOV (Night vs Day, since launch) | Night **₹475.08** · Day **₹575.30** |
| 5 | On-time delivery % (`delivered ≤ promised`) | Night **80.31%** (15-min SLA) · Day **66.58%** (10-min SLA) |
| 6 | Contribution margin per order (since launch) | Night **−₹21.52** · Day **+₹97.17** |
| 7 | City with worst night contribution margin/order | **Hyderabad (−₹52.14)** |
| 8 | Night repeat rate (2+ night orders since launch) | **85.72%** (7,687 / 8,968) |
| 9 | Refund rate (% of GMV, since launch) | Night **2.72%** · Day **1.81%** |
| 10 | Duplicate order rows removed | **3,702** (1,133 exact + 2,569 near-duplicates) |
| 11 | Raw rows with UTC timestamps (`legacy_pos`) | **102,224** (30.04%) |
| 12 | Experiment night orders/user (Free Delivery vs Control) | FD **0.7467** vs CT **0.6501** (**+14.85%** lift; faded to −0.03% by Week 16) |

Full queries and plain-English explanations live in [`12_business_questions_final_report.md`](12_business_questions_final_report.md) and [`reports/12_questions_plain_answers.md`](reports/12_questions_plain_answers.md).

---

## Business Definitions & Cost Assumptions

From `data/reference/cost_sheet.json` and `data/reference/cost_rider_by_hour.csv`:

- **Gross margin on goods:** 22%
- **Packaging cost:** ₹7 per order
- **Night store operating cost:** ₹2,300 per night-enabled store per night (allocated across all store-nights since launch, including zero-order nights)
- **Net revenue:** `0.22 × (GMV − discount) + delivery_fee`
- **Contribution margin:** `net_revenue − rider_cost − packaging_cost − night_store_cost_alloc`

---

## Project Structure

```text
Zippto-night-Owl/
├── .streamlit/
│   └── config.toml                 # Light theme tokens for Streamlit Cloud
├── dashboard/
│   ├── app.py                      # Main 9-page Streamlit entrypoint
│   ├── config.py                   # Color tokens, page registry, Plotly template
│   ├── components.py               # Reusable headers, KPI cards, chart & CSV helpers
│   ├── data_loader.py              # Cached loaders (Parquet/JSON cloud-first, CSV fallback)
│   ├── styles.css                  # Responsive dark-rail + flat-card UI styles
│   └── views/                      # p1_executive.py .. p9_ai_assistant.py
├── data/
│   ├── raw/                        # customers, stores, riders, experiment_assignment CSVs
│   ├── reference/                  # cost_sheet.json, cost_rider_by_hour.csv
│   └── processed/
│       ├── cloud/                  # Compact zstd Parquet + DQ audit JSON for cloud hosting
│       ├── order_analysis/         # Summary CSVs for Order Performance
│       ├── customer_analysis/      # Summary CSVs for Customer Performance
│       ├── store_analysis/         # Summary CSVs for Store Performance
│       ├── delivery_delay_analysis/# Delay & correlation summary CSVs
│       ├── experiment_analysis/    # A/B test & statistical test CSVs
│       └── unit_economics/         # Unit economics & answers_12_questions.csv
├── notebooks/
│   ├── 1_data_quality.ipynb        # Read-only raw data audit
│   ├── 2_data_cleaning.ipynb       # Deduplication, city, UTC→IST, refund & test fixes
│   ├── 3_data_transformation.ipynb # Joins dimensions and cost tables
│   ├── 4_business_analysis.ipynb   # Orders, Customers, Stores, Unit Economics, 12 Qs
│   ├── 5_experiment_analysis.ipynb # Delay correlations & Free-Delivery A/B test
│   └── financial_analysis.ipynb    # Deep-dive Unit Economics & pricing counterfactual
├── reports/
│   ├── Zippto_Night_Owl_Report.docx
│   ├── 12_questions_plain_answers.md
│   ├── order_performance_analysis.md
│   ├── customer_performance_analysis.md
│   ├── store_performance_analysis.md
│   ├── delivery_delay_analysis.md
│   ├── free_delivery_experiment_analysis.md
│   └── *_charts/                   # High-resolution report charts (PNG)
├── 12_business_questions_final_report.md
├── questions.md
└── requirements.txt
```

> **Note on large CSV files:** The four large raw/intermediate CSVs (`orders.csv`, `cleaned_orders.csv`, `merged_orders.csv`, `final_analysis.csv`) are excluded via `.gitignore` to keep the repository lightweight. The dashboard automatically loads the lossless compressed Parquet and JSON files in `data/processed/cloud/` (`merged_orders.parquet`, `final_analysis.parquet`, `dq_audit_summary.json`).

---

## Run Locally

```bash
git clone https://github.com/mithun41bk/Zippto-night-Owl.git
cd Zippto-night-Owl
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The app opens at `http://localhost:8501` with all 9 pages ready immediately.

### Optional: Connect a Live AI API (Page 9)
Page 9 (**Data Decision Assistant AI**) runs **100% free without any API key** using verified live dataset queries. To enable conversational LLM phrasing grounded in those exact verified numbers, add one of the following in **Streamlit Cloud → App → Settings → Secrets** (or paste temporarily in the app's expander):

```toml
GEMINI_API_KEY = "your-key-here"
# or:
# OPENAI_API_KEY = "your-key-here"
```

Never commit API keys to GitHub.

---

## Key Limitations & Data Notes

- **Daytime store cost is not provided** in `cost_sheet.json`, so day contribution margin excludes fixed store overhead.
- **No prep, pickup, GPS, or traffic timestamps** exist in the source data; delay correlations distinguish measured statistical associations from possible operational explanations.
- **Signup dates are left-censored:** 99.74% of customers signed up before `2026-08-03`, so signup-to-first-order timing is analyzed with that cohort limitation documented.
- **Refund lag:** Refund `-R` rows arrive exactly 6 hours after the original delivered order; attributing them back prevents a phantom 57th operating night on `2026-11-23`.

---

## Original Dataset Reference

Zippto Night Owl dataset (v1.1) — India AI Open, Round 2, Data Analyst (Build). See [`questions.md`](questions.md) for the original 12 business questions and definitions.
