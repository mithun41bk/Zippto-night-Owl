# Zippto Night Owl

## Should Zippto Expand Night-Time Delivery Operations?

**Analysis Period:** 3 August – 22 November 2026  
**Night Delivery Launch:** 28 September 2026  
**Cities:** Bengaluru, Mumbai, Gurugram, Hyderabad  
**Business Coverage:** 28 Stores | 240 Riders | 42,000 Customers

Zippto Night Owl is a business analytics project designed to evaluate whether food delivery between **12:00 AM and 4:00 AM IST** can become a sustainable business opportunity.

The project analyzes order performance, customer behaviour, store operations, delivery reliability, financial performance, and a free-delivery experiment using Python, Pandas, Plotly, and Streamlit.

> **Business Recommendation: Do not expand night delivery across all cities yet. Improve the operating model first.**
>
> Night demand is established, with an **85.72% repeat customer rate**. However, night operations currently lose **₹21.52 per order**, resulting in approximately **₹6.32 lakh in losses over eight weeks**. High fixed store costs and lower order density in Gurugram and Hyderabad are the main challenges. The free-delivery experiment also lost its initial impact, declining from **+36.57% in Week 9** to **−0.03% in Week 16**.

---

## Live Dashboard

**Application:** Streamlit + Plotly  
**Entry Point:** `dashboard/app.py`

- **GitHub Repository:** https://github.com/mithun41bk/Zippto-night-Owl
- **Deploy Dashboard:**[ https://share.streamlit.io/](https://zippto-night-owl-9mubvtkbjmx9qgypgqkega.streamlit.app/)

To deploy, connect the repository to Streamlit Community Cloud.

| Configuration | Value |
|---|---|
| Repository | `mithun41bk/Zippto-night-Owl` |
| Branch | `main` |
| Main file | `dashboard/app.py` |

### Dashboard Pages

1. **Executive Overview** — Business KPIs, weekly order and GMV trends, city performance, and Day vs Night comparisons.
2. **Order Analytics** — City demand, hourly trends, weekday patterns, AOV, and promotional code usage.
3. **Customer Analytics** — Customer distribution, repeat behaviour, ordering frequency, and customer tenure.
4. **Store Analytics** — Store distribution, night-enabled capacity, operating costs, and store-level demand.
5. **Rider & Delivery** — Delivery times, on-time rates, hourly delays, rider workload, and delivery performance.
6. **Experiment Analytics** — Free Delivery vs Control comparison, statistical tests, confidence intervals, and weekly experiment performance.
7. **Financial Analytics** — Contribution margin, unit economics, city profitability, and break-even analysis.
8. **Data Quality** — Duplicate records, missing values, timestamp conversion, and data-cleaning audit.
9. **Data Decision Assistant AI** — Interactive question answering based on verified project calculations, with optional Gemini or OpenAI integration.

---

## Key Findings — 12 Business Questions

All timestamps are normalized to `Asia/Kolkata` (IST).

**Night Definition:** 12:00 AM inclusive to 4:00 AM exclusive.  
**Launch Date:** 28 September 2026, 00:00 IST.

| # | Business Question | Verified Result |
|---:|---|---|
| 1 | Delivered orders after cleaning | **316,981** |
| 2 | Net GMV by city | Bengaluru: ₹32.12M; Mumbai: ₹29.16M; Gurugram: ₹17.02M; Hyderabad: ₹16.82M |
| 3 | Night order share since launch | **16.89%** |
| 4 | Average Order Value | Night: ₹475.08; Day: ₹575.30 |
| 5 | On-time delivery rate | Night: 80.31%; Day: 66.58% |
| 6 | Contribution margin per order | Night: −₹21.52; Day: +₹97.17 |
| 7 | Lowest night contribution margin by city | Hyderabad: −₹52.14/order |
| 8 | Night repeat customer rate | **85.72%** |
| 9 | Refund rate by GMV | Night: 2.72%; Day: 1.81% |
| 10 | Duplicate order records removed | **3,702** |
| 11 | Raw UTC timestamp records | **102,224 (30.04%)** |
| 12 | Free Delivery vs Control night orders per user | 0.7467 vs 0.6501 (+14.85% initial lift) |

Detailed findings and explanations are available in:

- `12_business_questions_final_report.md`
- `reports/12_questions_plain_answers.md`

---

## Business Definitions & Cost Assumptions

Reference files:

- `data/reference/cost_sheet.json`
- `data/reference/cost_rider_by_hour.csv`

| Parameter | Value |
|---|---:|
| Gross margin on goods | 22% |
| Packaging cost | ₹7/order |
| Night store operating cost | ₹2,300/store/night |
| Rider cost (00:00–03:59) | ₹58/hour |
| Rider cost (22:00–23:59) | ₹42/hour |
| Rider cost (06:00–21:59) | ₹34/hour |

**Net Revenue:**

`0.22 × (GMV − discount) + delivery_fee`

**Contribution Margin:**

`net_revenue − rider_cost − packaging_cost − night_store_cost_alloc`

Night store costs are allocated across all night-enabled stores for every operating night since launch, including zero-order nights.

---

## Project Structure

```text
Zippto-night-Owl/
│
├── .streamlit/
│   └── config.toml
│
├── dashboard/
│   ├── app.py
│   ├── config.py
│   ├── components.py
│   ├── data_loader.py
│   ├── styles.css
│   │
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
│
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
│
├── notebooks/
│   ├── 1_data_quality.ipynb
│   ├── 2_data_cleaning.ipynb
│   ├── 3_data_transformation.ipynb
│   ├── 4_business_analysis.ipynb
│   ├── 5_experiment_analysis.ipynb
│   └── financial_analysis.ipynb
│
├── reports/
│   ├── Zippto_Night_Owl_Report.docx
│   ├── 12_questions_plain_answers.md
│   ├── order_performance_analysis.md
│   ├── customer_performance_analysis.md
│   ├── store_performance_analysis.md
│   ├── delivery_delay_analysis.md
│   ├── free_delivery_experiment_analysis.md
│   └── *_charts/
│
├── 12_business_questions_final_report.md
├── questions.md
└── requirements.txt
```

### Processed Data for Cloud Deployment

The dashboard uses compact processed datasets from:

`data/processed/cloud/`

Important files include:

- `merged_orders.parquet`
- `final_analysis.parquet`
- `dq_audit_summary.json`

Large raw and intermediate order files are excluded from Git to keep the repository lightweight.

---

## Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/mithun41bk/Zippto-night-Owl.git
cd Zippto-night-Owl
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Dashboard

```bash
streamlit run dashboard/app.py
```

The application will be available at:

`http://localhost:8501`

---

## Optional AI API Configuration

The Data Decision Assistant works without an API key using verified project calculations.

For optional Gemini or OpenAI integration, configure Streamlit Community Cloud Secrets:

```toml
GEMINI_API_KEY = "your-key-here"

# Alternatively:
# OPENAI_API_KEY = "your-key-here"
```

Never commit API keys or credentials to GitHub.

---

## Business Recommendations

1. **End blanket free night delivery:** The initial experiment lift disappeared by Week 16. Restore the ₹25 night delivery fee.
2. **Prioritize Bengaluru:** It is closest to break-even and is projected to become profitable under the standard delivery fee.
3. **Optimize Mumbai:** Improve order economics and review promotional discounts before changing the store footprint.
4. **Review Gurugram and Hyderabad:** Evaluate reducing the night-enabled store footprint to improve order density and reduce fixed costs.
5. **Investigate night refunds and cancellations:** Examine stock availability, order accuracy, and fulfilment quality. Capture additional preparation and pickup timestamps to improve operational analysis.

---

## Limitations & Data Notes

- Daytime fixed store operating costs are unavailable in the source cost sheet.
- GPS, road distance, traffic, preparation, and pickup timestamps are not available.
- 99.74% of customers registered before the available order history begins, limiting signup-to-first-order analysis.
- Refund records are linked to original orders using `order_id` because refund timestamps are recorded six hours later.

---

## Use of AI Tools

AI tools assisted with data-quality checks, Pandas and Plotly development, statistical-test review, and dashboard implementation.

Generated figures and explanations were checked against saved analytical outputs. Incorrect AI-generated values identified during review were corrected using the calculated results.

---

## Dataset Reference

**Dataset:** Zippto Night Owl v1.1  
**Competition:** India AI Open — Round 2, Data Analyst (Build)

Refer to `questions.md` for the original business questions and definitions.
