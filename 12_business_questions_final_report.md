# Zippto Night Owl — 12 Business Questions and Answers

## 1. How many delivered orders remain after cleaning?
 — 316,981

We started with 340,249 raw rows. After removing 3,702 duplicate orders and 900 test orders, linking 10,005 refund rows back to their original orders (so they aren't double-counted as new orders), and separating out 8,661 cancelled orders, we are left with **316,981 real delivered orders** across 16 weeks.

About **97.3% of all valid orders** were successfully delivered.

## 2. What is net GMV by city since launch? — Total ₹95.12 million

After subtracting refunds from Gross Merchandise Value (GMV), **Bengaluru** is first (₹32.12M), **Mumbai** is second (₹29.16M), **Gurugram** is third (₹17.02M), and **Hyderabad** is fourth (₹16.82M).

The interesting part is why: every city spends almost the same amount per order and buys just as often. Bengaluru and Mumbai simply have roughly twice as many customers as Gurugram and Hyderabad.

| Rank | City | Net GMV |
|---:|---|---:|
| 1 | Bengaluru | ₹32.12M |
| 2 | Mumbai | ₹29.16M |
| 3 | Gurugram | ₹17.02M |
| 4 | Hyderabad | ₹16.82M |
| | **Total** | **₹95.12M** |

## 3. What share of orders since launch are night orders? — 16.89%

Since night delivery launched on 28 September 2026, nearly 1 in every 6 delivered orders (29,343 out of 173,726) came between midnight and 4 AM Indian Standard Time (IST).

Day orders stayed steady at around 18,000 per week, so night orders added fresh volume instead of pulling customers away from the daytime.

Most night demand happens right after midnight (219 orders/night at 12 AM) and drops sharply by 3 AM (53 orders/night).

## 4. What is the Average Order Value (AOV) for night vs day?

— Night ₹475.08 vs Day ₹575.30

People buy smaller baskets at night — about ₹100 less per order (17.4% smaller) than during the day.

That exact same pattern shows up in every single city. A smaller basket immediately gives Zippto less product margin to cover higher night-time delivery costs.

| Metric | Night | Day |
|---|---:|---:|
| Average Order Value | ₹475.08 | ₹575.30 |
| Difference | -₹100.22 | — |

## 5. What is the on-time % for night vs day?

— Night 80.31% vs Day 66.58%

At first glance, night looks much more reliable than day. But here is the catch: night orders have a **15-minute** promised delivery time (Service Level Agreement, SLA), while day orders have a **10-minute** SLA.

Actual night deliveries actually take **3.39 minutes longer** on average (12.51 minutes vs 9.12 minutes during the day).

So night hits its target more often mostly because the target is looser, while 1 in 3 day orders misses the tight 10-minute promise.

| Metric | Night | Day |
|---|---:|---:|
| Promised delivery time | 15 minutes | 10 minutes |
| Average actual delivery time | 12.51 minutes | 9.12 minutes |
| On-time delivery rate | 80.31% | 66.58% |

## 6. What is the contribution margin per order for night vs day?

— Night −₹21.52 vs Day +₹97.17

Daytime orders are very healthy, making **+₹97.17 per order** (+₹14.03 million total since launch).

Night orders lose **₹21.52 per order** (−₹631,513 total over 8 weeks).

Before fixed store costs, night orders actually earn **+₹48.71 per order**. They turn negative only because keeping 16 stores open every night costs ₹2,300 per store-night.

That amounts to **₹2,060,800 across 896 store-nights**, with **zero empty store-nights**, adding ₹70.23 to every night order.

*If you also subtract 22% margin lost on refunded GMV, Night drops slightly further to −₹24.36 and Day to +₹94.88.*

| Metric | Night | Day |
|---|---:|---:|
| Contribution margin per order | −₹21.52 | +₹97.17 |
| Total contribution margin | −₹631,513 | +₹14,030,314 |

## 7. Which city has the most negative contribution margin per night order?

— Hyderabad (−₹52.14/order)

Hyderabad loses the most money on each night order (−₹263,896 total), and Gurugram is right behind it (−₹50.65 per order, −₹265,380 total — slightly larger total loss because it had a few more orders).

Both cities only get about **23 orders per store-night**, when they need **46–48** to break even.

Together they cause **83.8% of all night losses**.

Mumbai (−₹9.41) and Bengaluru (−₹1.77) are much closer, and one store (`SBEN01`) is already profitable (+₹0.25 per order).

| City | Contribution per night order | Total night contribution |
|---|---:|---:|
| Hyderabad | −₹52.14 | −₹263,896 |
| Gurugram | −₹50.65 | −₹265,380 |
| Mumbai | −₹9.41 | −₹84,422 |
| Bengaluru | −₹1.77 | −₹17,816 |

## 8. What is the night repeat rate?

 — 85.72%

Out of 8,968 customers who tried night delivery since launch, **7,687 came back and ordered at least twice (85.72%)**.

That holds evenly across all four cities (84.7%–86.0%).

Customer interest in late-night delivery is clearly real — the challenge is the unit cost, not demand.

## 9. What is the refund rate (night vs day)?

 — Night 2.72% vs Day 1.81%

Because we linked every refund row back to its original order instead of trusting the refund's 6-hour-later timestamp, we see that night orders have a **1.5× higher refund rate** than day orders.

Interestingly, refunds aren't higher on late deliveries than on-time deliveries, which suggests stockouts, order accuracy, or product quality issues at night are worth checking.

| Metric | Night | Day |
|---|---:|---:|
| Refund rate by GMV | 2.72% | 1.81% |
| Relative difference | 1.5× | — |

## 10. How many duplicate order rows were removed?

 — 3,702

If you only ran a simple `drop_duplicates()` check across all columns, you would catch just **1,133** exact copies and miss **2,569** sneaky duplicates where one copy used a different city spelling (like `BLR` vs `Bengaluru`) or a different system timezone (app IST vs `legacy_pos` UTC).

Cleaning city names and timezones first let us catch all 3,702 duplicate `order_id` rows (3,685 real + 17 test).

## 11. How many raw rows contain UTC timestamps?

— 102,224 (30.04%)

Nearly one-third of the entire raw dataset came from `legacy_pos` and ended with `Z`, meaning Coordinated Universal Time (UTC) instead of IST.

If someone forgot to add 5 hours 30 minutes to those rows, **15,602 delivered orders** would get placed into the wrong day/night bucket and **171 orders** would land on the wrong side of the 28 September launch date — completely breaking every night vs day chart.

## 12. How do free-delivery and control groups compare?

 — 0.7467 vs 0.6501 night orders/user (+14.85% lift)

On the surface, giving away free night delivery looked like a win: it brought **14.85% more night orders per assigned user** over the 8-week period.

**When you look week by week, the real story appears:** the lift started huge in Week 9 (**+36.57%**), faded every single week as the excitement wore off, and completely disappeared by Week 16 (**−0.03%, `p = 0.994`**).

It also didn't bring in meaningfully more new night buyers (21.53% vs 21.18%, `p = 0.384`), and giving away ₹25 on every order cost **₹12.48 per assigned user** in lost variable margin.

Stopping free delivery immediately flips **Bengaluru profitable (+₹75.4K / 8 weeks)** and puts **Mumbai practically at break-even (−₹6.1K)**.