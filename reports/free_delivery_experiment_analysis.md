# Zippto Night Owl — Free-Delivery Experiment Analysis

This report evaluates the night free-delivery experiment (`free_delivery` vs `control`) across post-launch delivered orders (`2026-09-28` to `2026-11-22`, Indian Standard Time (IST)). All customer-level metrics use **all 42,000 assigned customers** as the denominator to avoid selection bias. Money values are in Indian Rupees (INR).

---

## 1. Experiment Setup & Assignment Balance

| Metric | Control (`₹25` night fee) | Free Delivery (`₹0` night fee) | Check |
|---|---:|---:|---|
| Assigned customers | **20,902** (49.77%) | **21,098** (50.23%) | Sample Ratio Mismatch (SRM) `p = 0.339` (balanced) |
| City mix | Balanced | Balanced | Chi-square `p = 0.493` (balanced) |
| Pre-launch orders / user | 3.414 | 3.408 | `p = 0.826` (balanced) |
| Pre-launch GMV / user | ₹1,972.91 | ₹1,961.78 | `p = 0.534` (balanced) |
| Night delivery fee adherence | 100% (`₹25`) | 100% (`₹0`) | Clean treatment split |

*(Signup tenure differs by 3.0 days — 253.6 vs 256.6, `p = 0.009` — a tiny random difference unrelated to night ordering.)*

![Experiment Group Split and City Balance](free_delivery_charts/01_group_distribution.png)

---

## 2. Customer Conversion Rate

| Metric | Control | Free Delivery | Abs Diff | Rel Lift | 95% Confidence Interval (CI) | Chi-square `p` |
|---|---:|---:|---:|---:|---:|---:|
| Any post-launch order | 89.46% | 89.50% | +0.04 pp | +0.05% | [−0.55, +0.63] pp | 0.9035 (NS) |
| At least one night order | 21.18% | 21.53% | +0.35 pp | +1.67% | [−0.43, +1.14] pp | 0.3837 (NS) |

Free delivery did **not** meaningfully convert new night customers or increase overall ordering reach.

![Customer Conversion Comparison](free_delivery_charts/02_conversion_comparison.png)

---

## 3. Order Frequency (Per Assigned Customer)

| Metric | Control | Free Delivery | Abs Diff | Rel Lift | 95% CI | Welch `t` `p` | Mann-Whitney `p` |
|---|---:|---:|---:|---:|---:|---:|---:|
| Total orders / user | 4.0714 | 4.2006 | +0.1292 | +3.17% | [+0.0635, +0.1949] | `0.00012` | `0.0177` |
| Day orders / user | 3.4213 | 3.4539 | +0.0326 | +0.95% | [−0.0260, +0.0912] | `0.2752` (NS) | `0.9189` |
| **Night orders / user** | **0.6501** | **0.7467** | **+0.0966** | **+14.85%** | [+0.0670, +0.1262] | `<0.0001` | `0.0161` |

Total orders were **88,625** (`free_delivery`) vs **85,101** (`control`). Night orders were **15,754** vs **13,589**. Day orders did not drop, so there is no evidence of daytime cannibalization.

![Order Frequency Comparison](free_delivery_charts/03_order_frequency.png)

---

## 4. Repeat-Order Rate (2+ Orders, All Assigned Customers)

| Metric | Control | Free Delivery | Abs Diff | Rel Lift | 95% CI | Chi-square `p` |
|---|---:|---:|---:|---:|---:|---:|
| 2+ post-launch orders (overall) | 75.46% | 75.57% | +0.11 pp | +0.15% | [−0.71, +0.93] pp | 0.8030 (NS) |
| **2+ night orders** | **17.63%** | **18.97%** | **+1.34 pp** | **+7.59%** | [+0.60, +2.08] pp | **`0.0004`** |

Existing night shoppers ordered more often during the experiment, even though overall repeat ordering stayed flat.

![Repeat Order Rate Comparison](free_delivery_charts/04_repeat_rate_comparison.png)

---

## 5. GMV, Average Order Value (AOV) & Margin Impact

| Metric | Control | Free Delivery | Abs Diff | Rel Lift | 95% CI | Welch `t` `p` |
|---|---:|---:|---:|---:|---:|---:|
| Total Gross Merchandise Value (GMV) / user | ₹2,272.46 | ₹2,346.43 | +₹73.97 | +3.25% | [+35.99, +111.95] | `0.00014` |
| Day GMV / user | ₹1,963.94 | ₹1,991.34 | +₹27.40 | +1.39% | [−7.69, +62.48] | `0.1259` (NS) |
| **Night GMV / user** | **₹308.51** | **₹355.09** | **+₹46.57** | **+15.10%** | [+32.03, +61.11] | `<0.0001` |
| Night AOV (per order) | ₹474.54 | ₹475.54 | +₹0.99 | +0.21% | — | `0.7072` (NS) |
| **Night CM before store cost / user** | **₹40.30** | **₹27.82** | **−₹12.48** | **−30.96%** | [−14.16, −10.80] | `<0.0001` |
| **Total CM before store cost / user** | **₹371.84** | **₹364.37** | **−₹7.47** | **−2.01%** | [−13.77, −1.16] | `0.0204` |

Night Contribution Margin (CM) before fixed store cost fell from **₹61.99/order** (`control`) to **₹37.26/order** (`free_delivery`). Scaled to all 42,000 users over 8 weeks, free delivery destroys **₹5.24 lakh** in variable margin — costing **₹129.20 in lost variable CM for every extra night order**.

![GMV and Contribution Margin per Customer](free_delivery_charts/05_gmv_per_customer.png)

---

## 6. Weekly Night Demand & Novelty Decay (Weeks 9–16)

| Week | Control Orders | Free Delivery Orders | Control / User | Free Delivery / User | Lift % | `p`-value |
|---:|---:|---:|---:|---:|---:|---:|
| 9 | 1,659 | 2,287 | 0.0794 | 0.1084 | **+36.57%** | `<0.0001` |
| 10 | 1,649 | 2,117 | 0.0789 | 0.1003 | **+27.19%** | `<0.0001` |
| 11 | 1,779 | 2,012 | 0.0851 | 0.0954 | +12.05% | `0.0023` |
| 12 | 1,652 | 1,908 | 0.0790 | 0.0904 | +14.42% | `0.0004` |
| 13 | 1,675 | 1,863 | 0.0801 | 0.0883 | +10.19% | `0.0112` |
| 14 | 1,703 | 1,934 | 0.0815 | 0.0917 | +12.51% | `0.0017` |
| 15 | 1,711 | 1,856 | 0.0819 | 0.0880 | +7.47% | `0.0620` (NS) |
| 16 | 1,761 | 1,777 | 0.0843 | 0.0842 | **−0.03%** | `0.9940` (NS) |

The headline `+14.85%` lift hides a complete **novelty effect**: by Week 16, lift disappeared entirely (`-0.03%`, `p = 0.994`) while Zippto continued giving away ₹25 on every night order.

![Weekly Night Demand and Novelty Effect](free_delivery_charts/06_night_demand_and_novelty.png)

---

## 7. Impact Summary & Business Decision

![Experiment Impact Summary](free_delivery_charts/07_experiment_impact_summary.png)

**Decision: DISCONTINUE** the blanket free-delivery offer.
1. It raised headline night orders (+14.85%) and night repeat rate (+1.34 pp), **but the lift vanished to 0% by Week 16**.
2. It did **not** meaningfully convert new night customers (`p = 0.384`) or change AOV.
3. It hurt unit economics sharply: night variable CM dropped **−30.96% per user** (`p < 0.0001`), and total day + night variable CM dropped **−₹7.47 per user** (`p = 0.020`).

*Saved outputs:* `data/processed/experiment_analysis/` (`experiment_group_summary.csv`, `customer_conversion_comparison.csv`, `order_frequency_comparison.csv`, `repeat_order_comparison.csv`, `gmv_per_customer_comparison.csv`, `night_demand_comparison.csv`, `statistical_test_results.csv`) and `notebooks/5_experiment_analysis.ipynb`.
