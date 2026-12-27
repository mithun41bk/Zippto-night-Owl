# Zippto Night Owl — Store Performance Analysis

This report covers the 3 store performance topics using `data/raw/stores.csv` (28 stores) joined by `store_id` to `data/processed/final_analysis.csv` (316,981 valid delivered orders from `2026-08-03` to `2026-11-22`). All timestamps are normalized to Indian Standard Time (IST), duplicates and test orders are excluded, and refunds are linked to original orders rather than counted as new orders. All money values are in Indian Rupees (INR).

---

## 1. Store Count and City-wise Store Distribution

- **Total stores:** **28** (all 28 are active with delivered orders, and 100% match their city in `stores.csv`)
- **Night-enabled stores (`night_enabled = True`):** **16** (4 per city)
- **Day-only stores (`night_enabled = False`):** **12** (3 per city)
- **Highest / lowest city store counts:** Every city is tied at **7 stores** each (no city has more or fewer stores than another).

| City | Total Stores | Night-Enabled Stores | Day-Only Stores | Store IDs (Night-Enabled / Day-Only) |
|---|---:|---:|---:|---|
| Bengaluru | 7 | 4 | 3 | `SBEN00–03` / `SBEN04–06` |
| Mumbai | 7 | 4 | 3 | `SMUM00–03` / `SMUM04–06` |
| Gurugram | 7 | 4 | 3 | `SGUR00–03` / `SGUR04–06` |
| Hyderabad | 7 | 4 | 3 | `SHYD00–03` / `SHYD04–06` |

Even though every city has the same 7 stores, Bengaluru and Mumbai handle roughly double the order volume per store of Gurugram and Hyderabad.

![Store Distribution and Orders](store_performance_charts/01_store_distribution_and_orders.png)

---

## 2. Night Operations Cost vs Day Operations Cost

From `data/reference/cost_sheet.json`:
- **Night store operating cost:** **₹2,300 per night-enabled store per night** (`00:00–04:00 IST`)
- **Operating nights since launch (`2026-09-28` to `2026-11-22`):** **56 nights**
- **Full store-night grid checked:** `16 stores × 56 nights` = **896 store-nights**
- **Zero-order store-nights:** **0** *(every night-enabled store had at least 10 orders on every single night since launch)*
- **Daytime store operating cost:** **Unavailable** — `cost_sheet.json` does not include a daytime store cost, so none is assumed or invented here.

| Metric | Night (`00:00–03:59 IST`, 16 Stores, 8 Wks) | Day (`04:00–23:59 IST`, 28 Stores, 16 Wks) |
|---|---:|---:|
| Total delivered orders | **29,343** | **287,638** |
| Total Gross Merchandise Value (GMV) | ₹13,940,154.26 | ₹165,691,051.94 |
| Total Net GMV (after refunds) | ₹13,561,155.98 | ₹162,695,496.77 |
| Total fixed store operating cost | **₹2,060,800.00** *(₹128,800/store)* | *Unavailable in cost sheet* |
| Average night orders per store | **1,833.9** *(32.75 per store-night)* | — |
| Fixed night store cost per order | **₹70.23** | *Unavailable in cost sheet* |

**Highest vs lowest night demand (among 16 night-enabled stores):**
- **Lowest night cost per order (highest demand):** `SBEN01` (**₹49.77/order**, 2,588 orders, 46.2/night), `SBEN00` (**₹51.17**, 2,517 orders), `SBEN02` (**₹51.64**, 2,494 orders), `SBEN03` (**₹52.12**, 2,471 orders), `SMUM02` (**₹55.73**, 2,311 orders).
- **Highest night cost per order (lowest demand):** `SHYD02` (**₹103.87/order**, 1,240 orders, 22.1/night), `SHYD00` (**₹102.22**, 1,260 orders), `SHYD01` (**₹101.98**, 1,263 orders), `SGUR00` (**₹101.50**, 1,269 orders), `SHYD03` (**₹99.23**, 1,298 orders).

Fixed night store cost per order in Hyderabad and Gurugram (**₹96–₹104**) is roughly **double** Bengaluru (**₹50–₹52**) because every store pays the same ₹128,800 fixed cost over 56 nights regardless of volume.

![Night Store Cost per Order and Density](store_performance_charts/02_night_cost_per_order_by_store.png)

---

## 3. Night vs Day Orders by Each Store

*(16-week view across all 28 stores. Post-launch night share for each night-enabled store is ~25%–27% of its Weeks 9–16 orders; see `store_night_day_orders.csv` for both shares.)*

| Store | City | Night Enabled | Total Orders | Night Orders | Day Orders | Night % | Day % | Night GMV (₹) | Day GMV (₹) | Avg Night Orders / Night |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SBEN01` | Bengaluru | Yes | 16,480 | 2,588 | 13,892 | 15.70% | 84.30% | 1,247,865.73 | 8,007,729.32 | **46.21** |
| `SBEN00` | Bengaluru | Yes | 16,363 | 2,517 | 13,846 | 15.38% | 84.62% | 1,190,278.19 | 8,015,881.64 | 44.95 |
| `SBEN02` | Bengaluru | Yes | 16,385 | 2,494 | 13,891 | 15.22% | 84.78% | 1,186,561.03 | 8,000,325.27 | 44.54 |
| `SBEN03` | Bengaluru | Yes | 16,370 | 2,471 | 13,899 | 15.09% | 84.91% | 1,181,921.30 | 8,012,504.72 | 44.12 |
| `SMUM02` | Mumbai | Yes | 14,948 | 2,311 | 12,637 | 15.46% | 84.54% | 1,110,059.18 | 7,300,513.31 | 41.27 |
| `SMUM01` | Mumbai | Yes | 15,048 | 2,248 | 12,800 | 14.94% | 85.06% | 1,055,543.88 | 7,341,866.50 | 40.14 |
| `SMUM03` | Mumbai | Yes | 14,808 | 2,245 | 12,563 | 15.16% | 84.84% | 1,038,089.02 | 7,231,500.33 | 40.09 |
| `SMUM00` | Mumbai | Yes | 14,781 | 2,169 | 12,612 | 14.67% | 85.33% | 1,039,988.57 | 7,275,321.27 | 38.73 |
| `SGUR01` | Gurugram | Yes | 8,646 | 1,340 | 7,306 | 15.50% | 84.50% | 621,964.12 | 4,231,799.80 | 23.93 |
| `SGUR03` | Gurugram | Yes | 8,590 | 1,322 | 7,268 | 15.39% | 84.61% | 621,189.03 | 4,197,642.12 | 23.61 |
| `SGUR02` | Gurugram | Yes | 8,724 | 1,308 | 7,416 | 14.99% | 85.01% | 625,167.21 | 4,288,767.44 | 23.36 |
| `SHYD03` | Hyderabad | Yes | 8,617 | 1,298 | 7,319 | 15.06% | 84.94% | 630,979.14 | 4,197,023.08 | 23.18 |
| `SGUR00` | Gurugram | Yes | 8,599 | 1,269 | 7,330 | 14.76% | 85.24% | 601,298.20 | 4,234,757.04 | 22.66 |
| `SHYD01` | Hyderabad | Yes | 8,687 | 1,263 | 7,424 | 14.54% | 85.46% | 603,621.90 | 4,282,220.43 | 22.55 |
| `SHYD00` | Hyderabad | Yes | 8,396 | 1,260 | 7,136 | 15.01% | 84.99% | 591,525.36 | 4,092,971.41 | 22.50 |
| `SHYD02` | Hyderabad | Yes | 8,621 | 1,240 | 7,381 | 14.38% | 85.62% | 594,102.40 | 4,258,196.84 | **22.14** |
| `SBEN06` | Bengaluru | No | 13,915 | 0 | 13,915 | 0.00% | 100.00% | 0.00 | 7,989,931.12 | 0.00 |
| `SBEN04` | Bengaluru | No | 13,832 | 0 | 13,832 | 0.00% | 100.00% | 0.00 | 7,930,392.02 | 0.00 |
| `SBEN05` | Bengaluru | No | 13,790 | 0 | 13,790 | 0.00% | 100.00% | 0.00 | 7,916,785.95 | 0.00 |
| `SMUM06` | Mumbai | No | 12,629 | 0 | 12,629 | 0.00% | 100.00% | 0.00 | 7,277,804.86 | 0.00 |
| `SMUM04` | Mumbai | No | 12,428 | 0 | 12,428 | 0.00% | 100.00% | 0.00 | 7,154,577.25 | 0.00 |
| `SMUM05` | Mumbai | No | 12,388 | 0 | 12,388 | 0.00% | 100.00% | 0.00 | 7,130,452.92 | 0.00 |
| `SGUR04` | Gurugram | No | 7,464 | 0 | 7,464 | 0.00% | 100.00% | 0.00 | 4,304,206.81 | 0.00 |
| `SGUR06` | Gurugram | No | 7,434 | 0 | 7,434 | 0.00% | 100.00% | 0.00 | 4,327,122.49 | 0.00 |
| `SGUR05` | Gurugram | No | 7,315 | 0 | 7,315 | 0.00% | 100.00% | 0.00 | 4,216,859.59 | 0.00 |
| `SHYD05` | Hyderabad | No | 7,285 | 0 | 7,285 | 0.00% | 100.00% | 0.00 | 4,177,654.55 | 0.00 |
| `SHYD06` | Hyderabad | No | 7,233 | 0 | 7,233 | 0.00% | 100.00% | 0.00 | 4,154,258.69 | 0.00 |
| `SHYD04` | Hyderabad | No | 7,205 | 0 | 7,205 | 0.00% | 100.00% | 0.00 | 4,141,985.17 | 0.00 |

- **Highest night demand store:** **`SBEN01`** (2,588 orders, ₹12.48 lakh GMV, 46.2/night).
- **Highest daytime demand store:** **`SBEN06`** (13,915 orders, ₹79.90 lakh GMV — a day-only store).
- **Lowest night-enabled store:** **`SHYD02`** (1,240 orders, ₹5.94 lakh GMV, 22.1/night). Zero night-enabled stores had zero orders on any night.
- **Night-enabled vs day-only comparison (avg per store, 16 weeks):**
  - Day orders are nearly identical: **10,295.0** (night-enabled) vs **10,243.2** (day-only).
  - Total orders are **18.4% higher** at night-enabled stores (**12,128.9** vs **10,243.2**) strictly because of the extra **1,833.9** night orders per store.

![Day vs Night Orders Across All 28 Stores](store_performance_charts/03_night_vs_day_orders_all_stores.png)

---

## Key Findings & Recommendations

1. **Equal store footprint creates uneven fixed-cost pressure:** Every city runs 4 night-enabled stores at ₹128,800 each over 56 nights, even though Gurugram and Hyderabad generate only half the night demand of Bengaluru (`22–24` vs `44–46` orders/night).
2. **Night demand adds incremental store volume without reducing day volume:** Night-enabled stores average the same ~10.3K day orders as day-only stores, plus ~1.8K extra night orders.
3. **Recommendations:**
   - Review consolidating night operations from **4 to 2 stores** in Gurugram and Hyderabad to cut fixed night store cost per order roughly in half (from ~₹100 toward ~₹50, closer to Bengaluru).
   - Keep tracking zero-order store-nights if night footprints change, and collect **daytime store operating costs** so full day-vs-night store P&L can be compared directly.

---

## Saved Outputs

- `data/processed/store_analysis/store_city_distribution.csv`
- `data/processed/store_analysis/store_night_cost_analysis.csv`
- `data/processed/store_analysis/store_night_day_orders.csv`
- `reports/store_performance_charts/` (`01`–`03` `.png`)
- `reports/store_performance_analysis.md` *(this report)*
