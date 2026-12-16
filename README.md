# Capstone1-Zepto-SaiRamGupta

## Part A — Data Cleaning (Dropping Duplicates & Making Data Consistent) & Weekly Roll-Up

### A3: Data-Quality Log

Before aggregating daily sales into weekly demand, I cleaned `raw_daily_sales.csv` using `clean_data.py`. Below is a summary of every cleaning rule applied, how many rows were impacted, and how each step was verified:

| Cleaning Step | What Was Done | Impact on Data | Verification / Proof |
| :--- | :--- | :--- | :--- |
| **1. Remove exact duplicates** | Dropped identical duplicate records from the raw sales log. | **50 rows** removed (30,374 → 30,324 rows) | `df.duplicated().sum()` returned `0` after cleaning. |
| **2. Standardize `sku_id`** | Trimmed extra whitespace and then I converted all SKU IDs to uppercase. | Distinct SKU codes consolidated from **96 → 33** | `df['sku_id'].nunique()` matched the exact **33 SKUs** in `sku_master.csv`. |
| **3. Convert `selling_price` to `price_inr`** | Stripped currency symbols/text (`₹`, `Rs. `) and cast values to integer `price_inr`. | All **30,324 rows** converted cleanly | `df['price_inr'].isna().sum() == 0` with integer data type. |
| **4. Flag extreme outliers (`units_sold > 1000`)** | Treated single-day sales above 1,000 units at one dark store as data-entry errors and set them to `NaN`. | **12 rows** blanked | `(df['units_sold'] > 1000).sum() == 0` in the cleaned dataset. |
| **5. Retain genuine missing values** | Left pre-existing blank `units_sold` entries as `NaN` rather than replacing them with zeros. | **242 existing blanks** I preserved (**254 total blanks**) | `df['units_sold'].isna().sum() == 254`; weekly roll-up produced **4,332 rows**. |

#### Why Keep `units_sold` Blanks Instead of Filling With Zero?

- **Do I actually need this column?** Yes. `units_sold` is the primary demand signal—without it, we cannot calculate weekly run-rates, rolling baselines, or festive multipliers.
- **What does a blank represent?** A blank (`NaN`) indicates a missing/unrecorded daily log or a removed entry error (`> 1,000` units)—it does **not** mean zero customers bought the item that day.
- **Would filling blanks with `0` invent information?** Yes. Putting `0` in place of missing logs would create fake "zero-sale" days, which would artificially pull down the weekly average (`7.0 * AVG(units_sold)`) and distort the demand baseline.


---

## Part B — Festive-Uplift Forecast

### B2: 4-Week Cluster Forecast (`origin = 144`, Weeks 145–148)

* **Output file:** `outputs/forecast_next4w.csv` (**120 rows**: 30 qualifying SKUs × 4 weeks)
* **Cold-start SKUs excluded (handled in Part E3):**
  * `SKU031` — Dark Chocolate Gift Box
  * `SKU032` — Sugar-Free Mithai Box
  * `SKU033` — Eco Clay Diya Set

**Weekly Cluster Forecast Summary (`python forecast.py` output):**

| Week No | Week Start | Festival Label | Cluster Forecast Units | Cluster Forecast Value (INR) |
| :--- | :--- | :--- | ---: | ---: |
| **145** | 2025-10-06 | None | 17,603.73 | INR 6,908,891 |
| **146** | 2025-10-13 | Diwali run-up | 23,751.02 | INR 9,592,995 |
| **147** | 2025-10-20 | Diwali | 29,851.68 | INR 12,222,900 |
| **148** | 2025-10-27 | Post-Diwali | 16,500.80 | INR 6,245,979 |

---

### B3: Top 3 SKUs per Category by 4-Week INR Value (`sql/02_rank_forecast.sql`)

```text
     category  category_rank sku_id             sku_name total_units  total_value_inr category_share_pct
    Beverages              1 SKU025   Rose Sharbat 750ml    3,881.56 INR 1,009,204.85             30.52%
    Beverages              2 SKU024  Coconut Water 200ml    2,607.24   INR 860,388.74             26.02%
    Beverages              3 SKU022   Filter Coffee 250g    4,907.62   INR 760,680.77             23.00%
Diyas & Decor              1 SKU012   Rangoli Colour Set    2,230.56 INR 1,070,670.31             37.12%
Diyas & Decor              2 SKU011 Clay Diya Pack of 12    1,641.46   INR 878,182.87             30.45%
Diyas & Decor              3 SKU015  Torana Door Hanging    1,617.23   INR 363,876.34             12.62%
   Dry Fruits              1 SKU006         Almonds 500g    1,811.93 INR 1,938,768.07             24.49%
   Dry Fruits              2 SKU007         Cashews 500g    1,830.24 INR 1,894,293.36             23.93%
   Dry Fruits              3 SKU008         Raisins 500g    1,749.08 INR 1,609,152.36             20.33%
       Snacks              1 SKU016     Namkeen Mix 400g    6,053.98 INR 1,119,986.19             36.65%
       Snacks              2 SKU020  Masala Peanuts 200g    3,286.56   INR 591,581.14             19.36%
       Snacks              3 SKU018          Chakli 250g    4,530.71   INR 475,725.03             15.57%
      Staples              1 SKU029            Sugar 1kg    5,475.38 INR 3,449,487.31             28.42%
      Staples              2 SKU026     Sunflower Oil 1L    3,447.44 INR 2,982,037.91             24.57%
      Staples              3 SKU030           Ghee 500ml    4,818.30 INR 2,794,611.32             23.03%
       Sweets              1 SKU005     Rasgulla Tin 1kg    2,344.56 INR 1,582,578.83             27.90%
       Sweets              2 SKU004 Motichoor Ladoo 500g    2,830.27 INR 1,273,620.09             22.46%
       Sweets              3 SKU002      Soan Papdi 500g    1,520.09 INR 1,254,076.05             22.11%