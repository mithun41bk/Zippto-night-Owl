# Zippto Night Owl

## Should Zippto expand night-time delivery operations?

**Project period:** 3 August – 22 November 2026  
**Night delivery launch:** 28 September 2026  
**Cities:** Bengaluru, Mumbai, Gurugram, Hyderabad  
**Coverage:** 28 stores, 240 riders, and 42,000 registered customers

Zippto Night Owl is a business analytics project that evaluates whether food delivery between **12:00 AM and 4:00 AM IST** can operate sustainably. It examines order activity, customer behaviour, store operations, delivery performance, a free-delivery experiment, and night-time unit economics.

The project uses Python and Pandas for data preparation and analysis, Plotly for visualizations, and Streamlit for the interactive dashboard.

> **Overall recommendation: Do not expand night delivery across all cities yet. Improve the operating model first.**
>
> Night demand is established: **85.72%** of customers who ordered at night placed at least two night orders. However, night operations currently lose **₹21.52 per order**, or approximately **₹6.32 lakh over eight weeks**. Fixed store costs and low order density in Gurugram and Hyderabad are major challenges. The free-delivery experiment also lost its initial lift, declining from **+36.57% in Week 9** to **−0.03% in Week 16** (`p = 0.994`).

---

## Dashboard

The project includes a Streamlit dashboard with nine interactive pages.

- **Application entrypoint:** `dashboard/app.py`
- **GitHub repository:** https://github.com/mithun41bk/Zippto-night-Owl
- **Deployment:** [Streamlit Community Cloud](https://share.streamlit.io/)

To deploy, connect the GitHub repository to Streamlit Community Cloud and use:

| Setting | Value |
|---|---|
| Repository | `mithun41bk/Zippto-night-Owl` |
| Branch | `main` |
| Main file path | `dashboard/app.py` |

### Dashboard pages

1. **Executive Overview** — Core KPIs, weekly order and GMV trends, city performance, Day vs Night comparisons, order status, and the business decision.
2. **Order Analytics** — City demand, hourly and weekday patterns, daily/weekly trends, average order value, and promotional code usage.
3. **Customer Analytics** — Customer distribution, new vs repeat customers, order frequency, tenure, and signup-to-first-order analysis.
4. **Store Analytics** — Store footprint, night-enabled capacity, operating costs per order, and Day vs Night demand by store.
5. **Rider & Delivery** — Promised vs actual delivery times, on-time rates, hourly delays, rider workload, and store-level delay patterns.
6. **Experiment** — Free Delivery vs Control results, statistical tests, confidence intervals, and weekly changes in the experiment effect. The page warns when active filters limit the experiment comparison.
7. **Financial** — Unit economics, contribution margin, city profitability, night store cost allocation, and break-even order density.
8. **Data Quality** — Raw-to-clean audit trail, duplicate analysis, missing values, timestamp conversion impact, and data-quality issues.
9. **Data Decision Assistant AI** — A question-and-answer interface based on verified project calculations, with decision-focused charts. Basic query functionality works without an API key; optional Gemini or OpenAI integration can provide conversational responses.

---

## Key findings: 12 business questions

All timestamps are normalized to `Asia/Kolkata` (IST).

- **Night period:** 12:00 AM inclusive to 4:00 AM exclusive.
- **Since launch:** Orders placed on or after `2026-09-28 00:00 IST`.
- **Cleaning rules:** Duplicate `order_id` records and test orders are excluded. Refund rows ending in `-R` are linked to their original orders rather than counted as new orders.

| # | Business question | Verified result |
|---:|---|---|
| 1 | How many delivered orders remain after cleaning across all 16 weeks? | **316,981** |
| 2 | What is net GMV by city since launch? | **Bengaluru:** ₹32,123,772 · **Mumbai:** ₹29,164,027 · **Gurugram:** ₹17,017,373 · **Hyderabad:** ₹16,815,853 |
| 3 | What share of orders since launch were placed at night? | **16.89%** (29,343 of 173,726 orders) |
| 4 | What is the average order value at night vs during the day? | **Night:** ₹475.08 · **Day:** ₹575.30 |
| 5 | What is the on-time delivery rate at night vs during the day? | **Night:** 80.31% (15-minute SLA) · **Day:** 66.58% (10-minute SLA) |
| 6 | What is contribution margin per order since launch? | **Night:** −₹21.52 · **Day:** +₹97.17 |
| 7 | Which city has the lowest night contribution margin per order? | **Hyderabad:** −₹52.14 |
| 8 | What share of night customers placed at least two night orders? | **85.72%** (7,687 of 8,968 customers) |
| 9 | What is the refund rate as a share of GMV? | **Night:** 2.72% · **Day:** 1.81% |
| 10 | How many duplicate order records were removed? | **3,702** (1,133 exact duplicates and 2,569 near-duplicates) |
| 11 | How many raw records contained UTC timestamps? | **102,224** (30.04%), from `legacy_pos` |
| 12 | How did free delivery compare with the control group on night orders per assigned customer? | **Free delivery:** 0.7467 · **Control:** 0.6501 · **Initial-period lift:** +14.85%; faded to −0.03% by Week 16 |

For detailed explanations, supporting metrics, and methodology, see:
- [`12_business_questions_final_report.md`](12_business_questions_final_report.md)
- [`reports/12_questions_plain_answers.md`](reports/12_questions_plain_answers.md)

---

## Business definitions and cost assumptions

The analysis uses `data/reference/cost_sheet.json` and `data/reference/cost_rider_by_hour.csv`.

| Item | Definition or assumption |
|---|---|
| Night window | 00:00–03:59 IST |
| Night launch | 28 September 2026, 00:00 IST |
| Gross margin on goods | 22% |
| Packaging cost | ₹7 per order |
| Night store operating cost | ₹2,300 per night for each night-enabled store |
| Rider cost | Hourly rates from `cost_rider_by_hour.csv` |
| Net revenue | `0.22 × (GMV − discount) + delivery_fee` |
| Contribution margin | `net_revenue − rider_cost − packaging_cost − night_store_cost_alloc` |

Night store cost is allocated across all night-enabled store-nights since launch, including any store-night with no orders. No zero-order store-nights were recorded during the analysis period.

Hourly rider rates are ₹58 for 00:00–03:59, ₹42 for 22:00–23:59, and ₹34 for 06:00–21:59.

---

## Project structure

```text
Zippto-night-Owl/
├── .streamlit/
│   └── config.toml
├── dashboard/
│   ├── app.py
│   ├── config.py
│   ├── components.py
│   ├── data_loader.py
│   ├── styles.css
│   └── views/
│       ├── p1_executive.py
│       ├── p2_orders.py
│       ├── p3_customers.py
│       ├── p4_stores.py
│       ├── p5_delivery.py
│       ├── p6_experiment.py
│       ├── p7_financial.py
│       ├── p8_data_quality.py
│       └── p9_ai_assistant.py
├── data/
│   ├── raw/
│   ├── reference/
│   └── processed/
│       ├── cloud/
│       ├── order_analysis/
│       ├── customer_analysis/
│       ├── store_analysis/
│       ├── delivery_delay_analysis/
│       ├── experiment_analysis/
│       └── unit_economics/
├── notebooks/
│   ├── 1_data_quality.ipynb
│   ├── 2_data_cleaning.ipynb
│   ├── 3_data_transformation.ipynb
│   ├── 4_business_analysis.ipynb
│   ├── 5_experiment_analysis.ipynb
│   └── financial_analysis.ipynb
├── reports/
│   ├── Zippto_Night_Owl_Report.docx
│   ├── 12_questions_plain_answers.md
│   ├── order_performance_analysis.md
│   ├── customer_performance_analysis.md
│   ├── store_performance_analysis.md
│   ├── delivery_delay_analysis.md
│   ├── free_delivery_experiment_analysis.md
│   └── *_charts/
├── 12_business_questions_final_report.md
├── questions.md
└── requirements.txt
```

### Dashboard data files

The dashboard uses compact processed files in `data/processed/cloud/`, including:

- `merged_orders.parquet`
- `final_analysis.parquet`
- `dq_audit_summary.json`

Large raw and intermediate order files (`orders.csv`, `cleaned_orders.csv`, `merged_orders.csv`, and `final_analysis.csv`) are excluded from Git to keep the repository manageable. The dashboard's data loader uses the cloud-ready Parquet and JSON files.

---

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/mithun41bk/Zippto-night-Owl.git
cd Zippto-night-Owl
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the dashboard

```bash
streamlit run dashboard/app.py
```

The application should open at `http://localhost:8501`.

---

## Optional AI API configuration

The Data Decision Assistant page supports basic question answering using verified project calculations without an API key.

An optional Gemini or OpenAI API key can be added through Streamlit Community Cloud **App settings → Secrets** to enable LLM-based conversational responses grounded in project results.

```toml
GEMINI_API_KEY = "your-key-here"

# Alternatively:
# OPENAI_API_KEY = "your-key-here"
```

Do not commit API keys or other credentials to GitHub.

---

## Recommendations

The findings support a selective approach rather than a broad night-delivery expansion.

1. **End blanket free night delivery.** The experiment's initial increase in night orders had disappeared by Week 16. Restore the ₹25 night delivery fee and monitor demand after the change.
2. **Prioritize Bengaluru.** It is closest to break-even and is projected to become profitable under the ₹25 fee scenario.
3. **Optimize Mumbai.** Mumbai is also close to break-even under the same pricing scenario. Review promotions and order economics before changing its operating footprint.
4. **Review Gurugram and Hyderabad.** These cities account for most night losses. Test whether a smaller night-enabled store footprint can improve order density and reduce fixed costs.
5. **Investigate night refunds and cancellations.** Night refunds account for 2.72% of GMV compared with 1.81% during the day. Review stock availability and order quality, and collect more detailed operational timestamps.

---

## Limitations and data notes

- **Daytime store operating costs:** These are not provided in `cost_sheet.json`, so daytime fixed store overhead is not included in the comparison.
- **Operational timestamps:** The source data does not include preparation, pickup, GPS, road-distance, or traffic information. Delivery-delay analysis therefore reports measured associations and does not claim to prove specific operational causes.
- **Signup history:** 99.74% of customers registered before the order history begins on 3 August 2026. Signup-to-first-order timing is therefore left-censored for most customers.
- **Refund timing:** Refund rows ending in `-R` are recorded six hours after their original delivered orders. Refunds are attributed using the original `order_id` to avoid misclassifying the operating period or creating an extra operating night.

---

## Use of AI tools

AI tools assisted with parts of the data-quality workflow, Pandas and Plotly development, statistical-test review, and dashboard implementation.

AI-generated figures and explanations were not treated as authoritative. Findings were checked against saved analysis outputs and calculated tables. During review, incorrect approximate values in an early AI-generated experiment note were identified and corrected using the computed results.

---

## Dataset reference

**Dataset:** Zippto Night Owl, v1.1  
**Competition:** India AI Open, Round 2 — Data Analyst (Build)

The original business questions and definitions are available in [`questions.md`](questions.md).
