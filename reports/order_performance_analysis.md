# Zippto Night Owl — Order Performance Analysis

This report covers the 6 order performance questions across 16 operating weeks (`2026-08-03` to `2026-11-22`). All times are in Indian Standard Time (IST) and all money values are in Indian Rupees (INR).

---

## Method & Timezone Check

We reused the cleaned files `data/processed/merged_orders.csv` (325,642 valid orders: delivered plus cancelled) and `data/processed/final_analysis.csv` (316,981 delivered orders).

- Removed 3,702 duplicate `order_id` rows and 900 test orders.
- Linked 10,005 refund rows (`-R`) back to their original orders instead of counting them as new orders.
- Treated missing promo codes as `NO_PROMO`.
- Kept delivery success rate on total valid orders (325,642). Used delivered orders (316,981) for Gross Merchandise Value (GMV), Average Order Value (AOV), delivery timing, promo order shares, and night vs day shares.
- Counted an order as on time when `delivered_minutes <= promised_minutes`.
- Defined Night as 00:00 up to 04:00 IST and Day as all other hours (stores are closed from 04:00 to 05:59 IST).

**Timezone fix (`created_at` → `created_at_ist`):**
`legacy_pos` rows (102,224 raw, 30.04%) end in `Z`, which means Coordinated Universal Time (UTC). We converted those to IST (+5:30). `app` rows (238,025 raw, 69.96%) were already in IST, so we kept them unchanged.

| order_id | source_system | raw `created_at` | `created_at_ist` |
|---|---|---|---|
| `O0281663` | `app` | `2026-11-10 18:02:19` | `2026-11-10 18:02:19` |
| `O0129039` | `app` | `2026-09-22 07:25:16` | `2026-09-22 07:25:16` |
| `O0012332` | `app` | `2026-08-04 12:01:43` | `2026-08-04 12:01:43` |
| `O0279716` | `legacy_pos` | `2026-11-04T18:32:24Z` | `2026-11-05 00:02:24` |
| `O0214449` | `legacy_pos` | `2026-10-17T19:45:55Z` | `2026-10-18 01:15:55` |
| `O0278731` | `legacy_pos` | `2026-11-07T21:22:09Z` | `2026-11-08 02:52:09` |

---

## 1. How many orders were delivered?

| Metric | Value |
|---|---:|
| Raw rows (`orders.csv`) | 340,249 |
| Duplicate `order_id` rows removed | 3,702 |
| Test orders removed | 900 |
| Refund rows linked (not new orders) | 10,005 |
| Total valid orders (delivered + cancelled) | **325,642** |
| Delivered orders | **316,981** |
| Cancelled orders | 8,661 (2.66%) |
| Delivery success rate | **97.34%** |
| Gross GMV | ₹179,631,206.20 |
| Linked refunds | ₹3,374,553.45 |
| Net GMV | ₹176,256,652.75 |

---

## 2. Which city generates the highest GMV?

| Rank | City | Orders | Order Share | Gross GMV (₹) | GMV Share | Net GMV (₹) | AOV (₹) | Active Customers | Orders / Customer | Stores | Orders / Store |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Bengaluru | 107,135 | 33.80% | 60,680,176.29 | 33.78% | 59,512,051.51 | 566.39 | 13,778 | 7.78 | 7 | 15,305 |
| 2 | Mumbai | 97,030 | 30.61% | 54,955,717.09 | 30.59% | 53,922,651.27 | 566.38 | 12,125 | 8.00 | 7 | 13,861 |
| 3 | Gurugram | 56,772 | 17.91% | 32,270,773.85 | 17.97% | 31,669,992.81 | 568.43 | 7,246 | 7.83 | 7 | 8,110 |
| 4 | Hyderabad | 56,044 | 17.68% | 31,724,538.97 | 17.66% | 31,151,957.16 | 566.06 | 7,185 | 7.80 | 7 | 8,006 |

**Why other cities generate less GMV:** Order volume explains the whole gap. Bengaluru has 13,778 ordering customers (nearly double Gurugram and Hyderabad). AOV (₹566–568), orders per customer (7.8–8.0), delivery success (~97.3%), refund rate (1.80%–1.93%), and store count (7 per city) are almost the same in every city.

![Gross GMV and Delivered Orders by City](order_performance_charts/01_city_gmv_and_orders.png)

---

## 3. What is the Average Order Value (AOV)?

- **Overall AOV:** **₹566.69** (median ₹511.17)
- **Day AOV:** **₹576.04** (median ₹520.21)
- **Night AOV:** **₹475.08** (median ₹429.37) — ₹100.96 lower than day (17.5% smaller)
- **Highest city + period:** **Gurugram — Day** at **₹578.29**
- **Lowest city + period:** **Gurugram — Night** at **₹471.39**

| City | Day AOV (₹) | Night AOV (₹) | Overall City AOV (₹) |
|---|---:|---:|---:|
| Bengaluru | 575.63 | 477.32 | 566.39 |
| Mumbai | 575.90 | 472.94 | 566.38 |
| Gurugram | 578.29 | 471.39 | 568.43 |
| Hyderabad | 574.79 | 478.21 | 566.06 |

![AOV by City and Time Period](order_performance_charts/02_aov_comparison.png)

---

## 4. How many orders are delivered late?

An order is on time when delivered on or before its promised time — the Service Level Agreement (SLA). Day orders have a **10-minute SLA** and night orders have a **15-minute SLA**.

| Scope | On-Time Orders | Late Orders | On-Time % | Late % | Promised SLA | Avg Delivered (min) |
|---|---:|---:|---:|---:|---:|---:|
| **Overall** | **214,986** | **101,995** | **67.82%** | **32.18%** | 10.46 min | 9.44 min |
| Day | 191,420 | 96,218 | 66.55% | 33.45% | 10.00 min | 9.12 min |
| Night | 23,566 | 5,777 | 80.31% | 19.69% | 15.00 min | 12.51 min |
| Bengaluru | 72,640 | 34,495 | 67.80% | 32.20% | 10.47 min | 9.45 min |
| Mumbai | 65,960 | 31,070 | 67.98% | 32.02% | 10.46 min | 9.42 min |
| Gurugram | 38,413 | 18,359 | 67.66% | 32.34% | 10.46 min | 9.45 min |
| Hyderabad | 37,973 | 18,071 | 67.76% | 32.24% | 10.45 min | 9.43 min |

Late orders arrive **2.82 minutes** past the promised time on average. Night looks more punctual largely because of the looser 15-minute SLA; actual night delivery still takes 3.39 minutes longer than day.

![Delivery Performance by City and Time Period](order_performance_charts/03_delivery_performance.png)

---

## 5. How many customers use promotional codes?

Out of **40,334** unique ordering customers:
- **27,487 customers (68.15%)** used a promo code at least once.
- **12,847 customers (31.85%)** placed only `NO_PROMO` orders.
- **56,990 delivered orders (17.98%)** used a promo code; **259,991 (82.02%)** had no promo.

| Promo Code | Orders | Order % | Unique Customers | Customer % | Period | Avg Discount (₹) |
|---|---:|---:|---:|---:|---|---:|
| `NO_PROMO` | 259,991 | 82.02% | 39,675 | 98.37% | Day & Night | 0.00 |
| `SAVE15` | 51,673 | 16.30% | 25,941 | 64.32% | Day only | 65.59 |
| `NIGHT15` | 5,317 | 1.68% | 4,056 | 10.06% | Night only | 59.82 |

| City | Promo Orders | Promo Order % | Unique Promo Customers | City Customer % |
|---|---:|---:|---:|---:|
| Bengaluru | 19,222 | 17.94% | 9,374 | 68.04% |
| Mumbai | 17,364 | 17.90% | 8,244 | 67.99% |
| Gurugram | 10,243 | 18.04% | 4,980 | 68.73% |
| Hyderabad | 10,161 | 18.13% | 4,889 | 68.04% |

*(Most customers used both promo and non-promo orders across the 16 weeks, so customer counts overlap between rows.)*

![Promo Code Usage by City](order_performance_charts/04_promo_usage_by_city.png)

---

## 6. How does night demand compare with daytime demand?

Night delivery launched on `2026-09-28` (Week 9), so Weeks 1–8 had zero night orders. Both views are shown below:

| Scope | Period | Orders | Order % | Gross GMV (₹) | GMV % | AOV (₹) | Late % |
|---|---|---:|---:|---:|---:|---:|---:|
| All 16 weeks | Day | 287,638 | 90.74% | 165,691,051.94 | 92.24% | 576.04 | 33.45% |
| All 16 weeks | Night | 29,343 | 9.26% | 13,940,154.26 | 7.76% | 475.08 | 19.69% |
| Since launch (W9–16) | Day | 144,383 | 83.11% | 83,063,651.18 | 85.63% | 575.30 | 33.42% |
| Since launch (W9–16) | Night | 29,343 | 16.89% | 13,940,154.26 | 14.37% | 475.08 | 19.69% |

**City-wise night orders (Weeks 9–16):**

| City | Night Orders | Share of All Night Orders | Night GMV (₹) | Night AOV (₹) | Night Late % |
|---|---:|---:|---:|---:|---:|
| Bengaluru | 10,070 | 34.32% | 4,806,626.25 | 477.32 | 19.74% |
| Mumbai | 8,973 | 30.58% | 4,243,680.65 | 472.94 | 19.27% |
| Gurugram | 5,239 | 17.85% | 2,469,618.56 | 471.39 | 20.08% |
| Hyderabad | 5,061 | 17.25% | 2,420,228.80 | 478.21 | 19.92% |

Night volume peaks right after midnight (`00:00 IST`: 219 orders/night) and falls steeply to `03:00 IST` (53 orders/night). Day demand peaks at `19:00–20:00 IST` (~235 orders/day). Hours `04:00–05:59 IST` are closed.

![Hourly Order Demand and Late Delivery Rate](order_performance_charts/05_hourly_and_night_day_demand.png)

---

## Key Takeaways & Limitations

- **Scale, not performance, drives city GMV:** All four cities have nearly identical AOV, orders per customer, delivery speed, and promo usage; Bengaluru wins because it has roughly twice the customer base of Gurugram and Hyderabad.
- **Day vs Night SLA difference matters:** Night appears more on time only because its promised SLA is 15 minutes vs 10 minutes during the day.
- **Watch the launch date:** Comparing 16-week totals makes night look smaller (9.26%) than its true post-launch share (16.89%).
- **Missing promo context:** Blank promo codes are treated as `NO_PROMO`, since the dataset does not show why a customer did not apply a code.
- **Raw timezone & refund traps fixed earlier:** 30.04% of raw timestamps were in UTC, and refunds arrived 6 hours after the original order.

*Saved tables:* `data/processed/order_analysis/` (`order_summary.csv`, `city_gmv_analysis.csv`, `aov_analysis.csv`, `delivery_performance.csv`, `promo_code_analysis.csv`, `night_day_analysis.csv`, `hourly_demand_analysis.csv`).
