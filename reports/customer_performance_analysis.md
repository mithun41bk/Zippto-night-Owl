# Zippto Night Owl — Customer Performance Analysis

This report covers the 4 customer analysis topics using `data/raw/customers.csv` (42,000 registered customers) joined by `customer_id` to `data/processed/final_analysis.csv` (316,981 valid delivered orders from `2026-08-03` to `2026-11-22`). All timestamps are normalized to Indian Standard Time (IST), duplicates and test orders are excluded, and refunds are linked to original orders (not counted as new orders). No `signup_date` values are missing (0 nulls).

---

## 1. Customer Profile and City-wise Distribution

- **Total unique registered customers:** **42,000** (`0` missing `signup_date`)
- **Active ordering customers (≥1 delivered order in 16 weeks):** **40,334** (**96.03%** of registered)
- **Zero-order customers (in the 16-week window):** **1,666** (3.97% of registered)
- **High-activity definitions (top 10% of active customers):**
  - By order frequency: **15 or more delivered orders** — **4,845 customers** (12.01% of active)
  - By total Gross Merchandise Value (GMV): **₹8,884.72 or more** — **4,034 customers** (10.00% of active, generating **26.30%** of total GMV)
  - Meeting either threshold: **5,149 customers** (12.77% of active)

| City | Registered Customers | % of Registered | Active Customers | Active % | High-Activity (≥15 Orders) | High-Value (≥₹8,885 GMV) | High-Activity (Either) | Avg Orders / Active | Avg GMV / Active (INR) | Top 10% GMV Share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Bengaluru** | **14,374** | 34.22% | 13,778 | 95.85% | **1,582** (11.48%) | **1,336** (9.70%) | **1,691** | 7.78 | 4,404.14 | 25.76% |
| **Mumbai** | 12,641 | 30.10% | 12,125 | 95.92% | 1,564 (**12.90%**) | 1,269 (**10.47%**) | 1,656 | **8.00** | **4,532.43** | 27.13% |
| **Gurugram** | 7,527 | 17.92% | 7,246 | 96.27% | 851 (11.74%) | 724 (9.99%) | 906 | 7.83 | 4,453.60 | 26.31% |
| **Hyderabad** | 7,458 | 17.76% | 7,185 | **96.34%** | 848 (11.80%) | 705 (9.81%) | 896 | 7.80 | 4,415.38 | 25.89% |

**Top 5 customers by total GMV (16 weeks):**
- `C016391` (Gurugram): **48 orders**, **₹31,293.80** gross GMV (Average Order Value (AOV) ₹651.95)
- `C004621` (Mumbai): **49 orders**, **₹29,592.98** gross GMV (AOV ₹603.94)
- `C016475` (Gurugram): **52 orders** *(highest frequency)*, **₹28,549.08** gross GMV (AOV ₹549.02)
- `C032112` (Mumbai): **46 orders**, **₹27,912.16** gross GMV (AOV ₹606.79)
- `C033832` (Hyderabad): **44 orders**, **₹26,845.03** gross GMV (AOV ₹610.11)

**Findings:**
- **Highest count of high-activity customers:** **Bengaluru** (`1,691` meeting either threshold; `1,582` by orders; `1,336` by GMV), driven by having the largest customer base.
- **Strongest engagement rate:** **Mumbai** leads slightly on orders per active customer (**8.00**), GMV per active customer (**₹4,532.43**), and high-activity share (**12.90%** of active customers hit 15+ orders). **Bengaluru** is slightly lowest on those per-customer averages (`7.78` orders, `₹4,404.14`), though the gap across all 4 cities is small (<3%).
- No income or demographic assumptions are made because the dataset contains only `customer_id`, `city`, and `signup_date`.

![Customer Profile by City](customer_performance_charts/01_customer_profile_by_city.png)

---

## 2. Customer Tenure, Ordering Time and Seasonality

Customer tenure is measured from `signup_date` to the latest valid order date (`2026-11-22`).

- **Mean tenure:** **310.1 days** (~10.2 months) | **Median:** **311 days** | **Range:** **111 to 510 days**
- **Average orders per tenure month (across 42,000 registered):** **0.88** *(note: `orders.csv` only covers 16 weeks, so older cohorts appear lower on orders-per-tenure-month even though their 16-week order count is flat at **7.5–7.6 orders/customer** across every tenure band!)*

| Tenure Band | Registered | Active | Delivered Orders | Avg Orders (16-Wk Window) | Avg Orders / Tenure Month |
|---|---:|---:|---:|---:|---:|
| ≤6 months (≤180d) | 7,427 | 7,118 | 55,703 | 7.50 | 1.60 |
| 6–9 months (181–270d) | 9,360 | 9,030 | 71,120 | 7.60 | 1.04 |
| 9–12 months (271–365d) | 10,034 | 9,626 | 76,149 | 7.59 | 0.73 |
| 12–15 months (366–450d) | 8,955 | 8,570 | 67,152 | 7.50 | 0.56 |
| 15+ months (451+d) | 6,224 | 5,990 | 46,857 | 7.53 | 0.48 |

**Ordering time & seasonality (IST):**
- **Most popular hours:** `19:00` (**26,211 orders**, 8.27%), `20:00` (**26,092**, 8.23%), `21:00` (**23,285**, 7.35%), `18:00` (**23,077**, 7.28%), and `17:00` (**20,414**, 6.44%).
- **Day of week:** Almost completely flat — `45,129` (Thursday) to `45,470` (Wednesday), ~14.2–14.3% every day. No weekend surge.
- **Weekly trend:** Pre-launch Weeks 1–8 held steady at **17,698–18,132 orders/week**. Starting Week 9 (night launch on `2026-09-28`), total orders jumped to **21,422–21,968 orders/week** while Day orders stayed steady (~18,000/week).
- **Monthly orders per day:** August (`2026-08`, 29 days): **2,559/day** | September (30 days): **2,619/day** | October (31 days): **3,106/day** | November (22 days): **3,087/day**.

![Tenure, Ordering Time and Seasonality](customer_performance_charts/02_tenure_ordering_time_seasonality.png)

---

## 3. Repeat Customer and Order Analysis

*(Denominator noted explicitly: active customers = 40,334; registered customers = 42,000; delivered orders = 316,981.)*

| City | Registered | Active | One-Time (1 Order) | Repeat (2+ Orders) | Repeat Rate (% of Active) | Repeat Rate (% of Registered) | Repeat-Customer Orders | % of Orders from Repeat | Avg Orders / Active | Median Gap (Days) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **All Cities** | **42,000** | **40,334** | **2,723** | **37,611** | **93.25%** | **89.55%** | **314,258** | **99.14%** | **7.86** | **6.51** |
| Bengaluru | 14,374 | 13,778 | 953 | 12,825 | 93.08% | 89.22% | 106,182 | 99.11% | 7.78 | 6.59 |
| Mumbai | 12,641 | 12,125 | 793 | 11,332 | **93.46%** | 89.64% | 96,237 | **99.18%** | **8.00** | **6.37** |
| Gurugram | 7,527 | 7,246 | 477 | 6,769 | 93.42% | **89.93%** | 56,295 | 99.16% | 7.83 | 6.54 |
| Hyderabad | 7,458 | 7,185 | 500 | 6,685 | 93.04% | 89.64% | 55,544 | 99.11% | 7.80 | 6.52 |

- **Highest repeat-order frequency customers:** `C016475` (Gurugram, **52** orders), `C004621` (Mumbai, **49**), `C016391` (Gurugram, **48**), `C032112` (Mumbai, **46**), `C033832` (Hyderabad, **44**).
- **Consecutive order gap (276,647 repeat intervals):** Median **6.51 days** | Mean **10.61 days** | 25th–75th pct: **2.60 to 14.01 days**.
  - Distribution: `≤1 day` **10.77%** | `1–3 days` **17.59%** | `3–7 days` **24.00%** | `7–14 days` **22.60%** | `14–30 days` **17.79%** | `30+ days` **7.25%**.
- *(For reference, among night-only shoppers: **7,687 / 8,968 = 85.72%** placed 2+ night orders.)*

![Repeat Customer Analysis](customer_performance_charts/03_repeat_customer_analysis.png)

---

## 4. Customer Sign-up and First-order Timing

- **Signup period:** `2025-06-30` to `2026-08-03`. Sign-ups are nearly uniform across full months (~2,900–3,300/month).
- **Peak signup month:** **May 2026** (**3,324 sign-ups**), followed by July 2026 (3,289) and December 2025 (3,269).
- **Peak signup week:** **`2026-05-04` to `2026-05-10`** (**802 sign-ups**).
- **Observed first-order timing (all 40,334 active customers / 42,000 registered):**
  - Same day (`0 days`): **6** (0.01% of active | 0.01% of registered)
  - `1–7 days`: **173** (0.43% of active | 0.41% of registered)
  - **Within 7 days (`0–7 days`):** **179** (0.44% of active | 0.43% of registered)
  - More than 7 days (`>7 days`): **40,155** (99.56% of active | 95.61% of registered)
  - No order in window: **1,666** (3.97% of registered)

**Critical data limitation (left-censoring):**
**41,892 of 42,000 customers (99.74%) signed up *before* `orders.csv` starts on `2026-08-03`.** Their true first orders happened before the dataset window, which makes overall signup-to-first-order times look artificially huge (median **220 days**).

**Unbiased day-zero cohort (`signup_date == 2026-08-03`, `n = 108` customers, `105` ordered):**
- Same day (`0 days`): **6** (**5.7%** of active)
- `1–7 days`: **32** (**30.5%** of active — **36.2% within 7 days**)
- `>7 days`: **67** (**63.8%** of active)
- **Median:** **12.0 days** | **Mean:** **22.6 days**

**Observed city comparison (note: all 4 cities are equally affected by left-censoring):**

| City | Active Customers | Same Day (0d) | 1–7 Days | >7 Days | % Within 7d (Active) | Mean Days | Median Days |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gurugram *(shortest)* | 7,246 | 3 | 36 | 7,207 | **0.54%** | **218.14** | **217.0** |
| Hyderabad | 7,185 | 0 | 31 | 7,154 | 0.43% | 219.74 | 220.0 |
| Bengaluru | 13,778 | 1 | 43 | 13,734 | 0.32% | 220.10 | 221.0 |
| Mumbai *(longest)* | 12,125 | 2 | 63 | 12,060 | **0.54%** | 220.22 | 221.0 |

![Sign-ups vs Observed First Orders](customer_performance_charts/04_signup_and_first_order.png)

---

## Key Findings & Recommendations

1. **Retention is very strong and uniform:** **93.25%** of active customers reorder (generating **99.14%** of delivered orders), with a median gap of **6.5 days**.
2. **Customer engagement is flat across tenure and cities:** Customers who joined 15+ months ago place the same ~7.5 orders per 16 weeks as recent sign-ups. Mumbai edges out other cities slightly (`8.00` orders/active, `₹4,532` GMV), while Bengaluru holds the largest pool of high-activity customers (`1,691`).
3. **Demand is heavily time-of-day driven, not weekday/weekend driven:** Orders peak in the evening (`17:00–21:00 IST`) and are flat Monday–Sunday.
4. **Recommendations:**
   - **Pull historical pre-August 2026 orders** (or track new post-August sign-up cohorts) before setting onboarding or first-order conversion targets — the current dataset cannot accurately measure signup-to-first-order speed for 99.7% of users.
   - **Target the 6–14 day reorder window** (where median gaps sit) with gentle retention nudges, and check whether the **1,666 zero-order registered customers** are dormant pre-August users or unactivated accounts.
   - **Grow customer acquisition in Gurugram and Hyderabad**, since engagement and repeat rates there already match Bengaluru and Mumbai.

---

## Saved Outputs

- `data/processed/customer_analysis/customer_profile_analysis.csv`
- `data/processed/customer_analysis/customer_tenure_analysis.csv`
- `data/processed/customer_analysis/repeat_customer_analysis.csv`
- `data/processed/customer_analysis/signup_first_order_analysis.csv`
- `reports/customer_performance_charts/` (`01`–`04` `.png`)
- `reports/customer_performance_analysis.md` *(this report)*
