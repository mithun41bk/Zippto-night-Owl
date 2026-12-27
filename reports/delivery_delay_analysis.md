# Zippto Night Owl — Delivery Delay & Correlation Analysis

This report compares promised delivery time — the Service Level Agreement (SLA) — against actual delivery time across **316,981** valid delivered orders (`2026-08-03` to `2026-11-22`). All times use normalized Indian Standard Time (IST), after converting `legacy_pos` Coordinated Universal Time (UTC) timestamps (+5:30), removing duplicate `order_id` rows, and excluding test orders.

`delay_minutes = delivered_minutes − promised_minutes` (positive = late, zero or negative = on time).

All outputs are saved separately in `data/processed/delivery_delay_analysis/` and `reports/delivery_delay_charts/`. No existing project files were modified.

---

## Promised vs Actual Delivery Time

| Period | Orders | Promised SLA | Avg Delivered | Mean Delay | Median Delay | 90th Pct Delay | Late Orders | Late % | Avg Delay When Late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Day | 287,638 | 10.00 min | 9.12 min | −0.88 min | −1.0 min | +3.0 min | 96,218 | 33.45% | +2.84 min |
| Night | 29,343 | 15.00 min | 12.51 min | −2.49 min | −2.0 min | +2.0 min | 5,777 | 19.69% | +2.47 min |

The linear fit across all 316,981 orders is:

`delivered_minutes = 0.68 × promised_minutes + 2.33` (**Pearson `r = +0.285`, `R² = 0.081`, `p < 0.0001`**)

Promised SLA is the **strongest measured relationship** in the dataset. Night orders actually take **3.39 minutes longer** than day orders, yet look more punctual (`19.69%` late vs `33.45%` day) because the night SLA is 5 minutes looser (`15` vs `10` min).

![Promised vs Actual Delivery Time](delivery_delay_charts/01_promised_vs_actual_delivery.png)

---

## 1. At what hours do delivery delays occur most frequently?

- **By late rate (percentage):** Highest rates are in day hours `17:00` (**33.94%**), `20:00` (**33.90%**), `21:00` (**33.73%**), `16:00` (**33.72%**), and `23:00` (**33.70%**).
- **By late order count:** Evening peak drives the most late orders simply because volume is highest — `20:00` (**8,845**), `19:00` (**8,805**), `21:00` (**7,855**), `18:00` (**7,653**), and `17:00` (**6,928**).
- **Statistical test inside the same SLA:**
  - Day hours (`06:00–23:59`, 10-min SLA): chi-square `p = 0.216`, Analysis of Variance (ANOVA) `p = 0.448` — **no significant hourly difference** (late rate stays flat between `32.3%` and `33.9%`).
  - Night hours (`00:00–03:59`, 15-min SLA): chi-square `p = 0.097`, ANOVA `p = 0.159` — **no significant hourly difference** (`19.1%` to `20.6%`).

![Late Delivery Rate and Mean Delay by Hour](delivery_delay_charts/02_delay_by_hour.png)

---

## 2. Which cities experience the highest average delays?

Average delay is almost identical across all four cities:

| City | Day Mean Delay (10-min SLA) | Day Late % | Night Mean Delay (15-min SLA) | Night Late % | All-Hours Mean Delay |
|---|---:|---:|---:|---:|---:|
| Gurugram | −0.870 min | 33.58% | −2.445 min | 20.08% | **−1.015 min** (highest) |
| Bengaluru | −0.870 min | 33.49% | −2.491 min | 19.74% | −1.023 min |
| Hyderabad | −0.878 min | 33.47% | −2.489 min | 19.92% | −1.024 min |
| Mumbai | −0.894 min | 33.32% | −2.501 min | 19.27% | −1.043 min (lowest) |

ANOVA and Kruskal-Wallis tests show **no statistically significant difference between cities** overall (`p = 0.391` / `p = 0.438`), within Day (`p = 0.413`), or within Night (`p = 0.822`).

---

## 3. Are delays associated with specific stores or operating periods?

- **Operating period matters strongly:** Night (15-min SLA) averages **−2.49 min** (`19.69%` late) vs Day (10-min SLA) at **−0.88 min** (`33.45%` late).
- **Specific stores do not show meaningful differences:** Comparing all 28 stores within Day hours only (10-min SLA), late rates cluster tightly from **32.52% (`SGUR02`)** to **35.09% (`SGUR05`)** — ANOVA `F = 0.913, p = 0.594` (consistent with random noise).
- **Night-enabled vs day-only stores (during Day hours):** Mean delay is `−0.8792 min` vs `−0.8786 min` (`t = −0.049, p = 0.961`) — virtually identical.

![Late Delivery by City and All 28 Stores](delivery_delay_charts/03_delay_by_city_and_store.png)

---

## 4. Is there a relationship between order volume and delivery delays?

Here there is an important **Simpson's paradox** trap:
- **Mixed (ignoring Day vs Night SLA):** `store_hour_orders` vs `delay_minutes` appears slightly negative (`r = −0.045, p < 0.0001`), which could wrongly suggest busy hours are faster.
- **Within the same SLA (the fair test):**
  - Day store-hours (`n = 53,608` store-hours): **linear slope = `+0.0015 min/order`, `r = +0.0027`, `R² = 0.00001`, `p = 0.529`**.
  - Night store-hours (`n = 3,529` store-hours): **linear slope = `−0.0060 min/order`, `r = −0.0206`, `R² = 0.00042`, `p = 0.222`**.
  - Day order-level `city_hour_orders`: `r = +0.0023, p = 0.211`. Day `store_day_orders`: `r = +0.0001, p = 0.978`.

Measured order volume has **no meaningful linear relationship** with delivery delays once Day and Night are analyzed separately.

![Order Volume vs Delivery Delay Linear Regression](delivery_delay_charts/04_volume_vs_delay_regression.png)

---

## 5. Is rider workload associated with increased delays?

- **Rider-level (`n = 240` riders):** Riders in Bengaluru and Mumbai carry nearly **2×** the total orders (`1,550–1,875`) of riders in Gurugram and Hyderabad (`869–1,020`), yet average delay is flat across both groups (`r = −0.069, R² = 0.005, p = 0.288`; Day-only ANOVA across riders `p = 0.076`).
- **Overall linear correlation (order-level Day):** `rider_hour_orders` vs `delay_minutes` is statistically tiny (`r = +0.0043, R² = 0.00002, p = 0.023`); `rider_day_orders` is flat (`r = −0.0007, p = 0.706`).
- **Small threshold bump at the high tail (Day, 10-min SLA):**
  - `1–3 orders/rider-hour`: **33.39%** late
  - `4+ orders/rider-hour` (`n = 13,866` orders): **34.65%** late (`+1.26 pp`, chi-square `p = 0.0023`)
  - `7 orders/rider-hour` (`n = 147` orders): **41.50%** late (`p = 0.046` — small sample, directional only)

So normal rider load has almost zero effect, with a slight tail uptick only when a rider handles 4+ orders in the same hour during the day.

![Rider Workload and Correlation Matrix](delivery_delay_charts/05_rider_workload_and_correlation_heatmap.png)

---

## 6. Strongest Correlations & Possible Bottleneck Explanations

### Strongest Measured Correlations (`correlations_summary.csv`)

| Scope | Variables | Pearson `r` | Spearman `ρ` | Linear Slope | `R²` | `p`-value |
|---|---|---:|---:|---:|---:|---:|
| All Delivered | `promised_minutes` vs `delivered_minutes` | **+0.2853** | +0.2609 | +0.6787 | 0.0814 | `<0.0001` |
| All Delivered | `promised_minutes` vs `delay_minutes` | **−0.1396** | −0.1244 | −0.3213 | 0.0195 | `<0.0001` |
| All Delivered | `promised_minutes` vs `is_late` | **−0.0854** | −0.0854 | −0.0275 | 0.0073 | `<0.0001` |
| All Delivered | `store_hour_orders` vs `delay_minutes` *(confounded)* | −0.0450 | −0.0279 | −0.0361 | 0.0020 | `<0.0001` |
| Day Only (10m SLA) | `rider_hour_orders` vs `delay_minutes` | +0.0043 | +0.0029 | +0.0153 | 0.0000 | `0.0225` |
| Day Only (10m SLA) | `store_hour_orders` vs `delay_minutes` | +0.0017 | +0.0016 | +0.0015 | 0.0000 | `0.3696` |
| Day Only (10m SLA) | `gmv` vs `delay_minutes` | −0.0032 | −0.0037 | −0.0000 | 0.0000 | `0.0860` |
| Day Only (10m SLA) | `is_weekend` vs `delay_minutes` | +0.0021 | +0.0014 | +0.0152 | 0.0000 | `0.2612` |
| Rider Level (n=240) | `orders` vs `mean_delay` | −0.0689 | — | −0.0000 | 0.0047 | `0.2880` |

### Measured Evidence vs Possible Explanations (Traffic / Store Bottlenecks)

- **No measurable rush-hour traffic signature in this dataset:**
  - Evening peak (`18:00–21:59`) vs early/late off-peak (`06:00–07:59, 23:00`): `−0.867` vs `−0.864 min` (`p = 0.892`).
  - Weekend vs weekday (Day): `−0.868` vs `−0.883 min` (`p = 0.262`).
  - Gross Merchandise Value (GMV) quartile (proxy for basket size): flat from `33.1%` to `33.7%` late.
  - Pre-launch vs post-launch Day delay: `−0.880` vs `−0.878 min` (`p = 0.889`).
- **What we *cannot* prove from this data:** There are no pick/pack timestamps, rider dispatch timestamps, route distance, GPS logs, weather, or road-traffic feeds. So we **cannot claim** delays are caused by traffic congestion or slow store staff.
- **What the measured pattern *does* indicate:** Because actual Day delivery time has a steady mean of `9.12 min` and standard deviation of `3.28 min` across all hours, cities, stores, and order volumes, the **33.45% late rate looks driven primarily by an aggressive 10-minute SLA relative to baseline delivery-time variance** (plus a small tail bump when a rider handles 4+ orders in the same hour).

---

## Recommendations

1. **Instrument step-level timestamps before blaming traffic or stores:** Log `order_accepted_at`, `packed_at`, `rider_assigned_at`, `picked_up_at`, and delivery distance so store-prep time and travel time can be separated.
2. **Test dynamic SLA promises:** Calibrate promised minutes to realistic baseline times (or communicate a 12-min Day promise) instead of a flat 10-min promise that misses 1 in 3 orders.
3. **Monitor the `4+` orders/rider-hour tail:** Track concurrent rider load during Day peak hours (`17:00–21:00 IST`) where late counts are highest and the small `+1.26 pp` tail bump appears.
4. **Always compare within the same SLA:** Report Day and Night delay metrics separately so looser Night promises do not distort operational tracking.

---

## Saved Outputs

- `data/processed/delivery_delay_analysis/correlations_summary.csv`
- `data/processed/delivery_delay_analysis/delay_by_hour.csv`
- `data/processed/delivery_delay_analysis/delay_by_city.csv`
- `data/processed/delivery_delay_analysis/delay_by_store.csv`
- `data/processed/delivery_delay_analysis/delay_by_rider.csv`
- `data/processed/delivery_delay_analysis/delay_by_volume_bins.csv`
- `data/processed/delivery_delay_analysis/delay_by_rider_workload.csv`
- `data/processed/delivery_delay_analysis/delay_by_dow_and_rush.csv`
- `reports/delivery_delay_charts/` (`01`–`05` `.png`)
- `reports/delivery_delay_analysis.md` *(this report)*
