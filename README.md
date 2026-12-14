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