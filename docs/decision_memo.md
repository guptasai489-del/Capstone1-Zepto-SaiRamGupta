# Decision Memo: Diwali 2025 Dark-Store Inventory Plan

**To:** Category & Dark-Store Operations Team (Andheri Cluster)  
**From:** Sai Ram Gupta  
**Date:** 2026-12-18  
**Horizon:** Weeks 145–148 (`2025-10-06` to `2025-11-02`)

## Executive Summary
For the 30 established SKUs, 4-week Diwali-season demand is forecast at **87,707.23 units** worth **INR 34,970,765**. Peak demand lands in **Week 147 (Diwali, `2025-10-20`)** at **29,851.68 units (INR 12,222,900)** — roughly 70% above Week 145.

## Weekly Stocking Plan (Established SKUs)
| Week | Start Date | Label | Forecast Units | Forecast Value (INR) |
| :--- | :--- | :--- | ---: | ---: |
| 145 | 2025-10-06 | None | 17,603.73 | INR 6,908,891 |
| 146 | 2025-10-13 | Diwali run-up | 23,751.02 | INR 9,592,995 |
| 147 | 2025-10-20 | Diwali | 29,851.68 | INR 12,222,900 |
| 148 | 2025-10-27 | Post-Diwali | 16,500.80 | INR 6,245,979 |

## Cold-Start SKUs (Tracked Separately)
Three newly launched SKUs (`SKU031`, `SKU032`, `SKU033`, launched `2025-09-08`) have only **2 non-festive weeks** of history and are excluded from the core model. Using category-average baselines and festive multipliers, their 4-week demand is estimated separately at **5,864.91 units** worth **INR 2,627,918.61**, with a wider **±35%** planning buffer.

## Recommendation & Risk Controls
1. **Front-load festive stock** before `2025-10-13` for high-value winners: `SKU029` (Sugar 1kg), `SKU006` (Almonds 500g), `SKU005` (Rasgulla Tin 1kg), and `SKU012` (Rangoli Colour Set).
2. **Use calibrated bounds** (`lower_units` to `upper_units`, covering 96.67% of backtest actuals; festive MAPE **10.39%** vs **28.17%** no-uplift) to balance stockouts against post-Diwali overstock.
3. **Cap cold-start orders conservatively** and review `SKU031`–`SKU033` weekly after launch.