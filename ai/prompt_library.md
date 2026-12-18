```markdown
# Prompt Library (`ai/prompt_library.md`)

## D1: Prompt for Festive Multipliers (R2, R3, R4)

* **Task:** Write a Python function `festive_multipliers(weekly_df, sku_df, origin)` that computes historical festive uplift multipliers per `(category, festival_label)` using only data where `week_no <= origin`.

* **Context:**
  * `weekly_demand.csv` columns: `sku_id` (str), `week_no` (int), `week_start` (str, YYYY-MM-DD), `is_festive_week` (int: `0` non-festive, `1` festive), `festival_label` (str; `NaN` in pandas / `NULL` in SQLite when non-festive), `weekly_units` (float), `price_inr` (int).
  * `sku_master.csv` columns: `sku_id` (str), `sku_name` (str), `category` (str), `launch_date` (str).
  * **Rule R2 (Baseline):** For a SKU and week `W`, baseline is the mean `weekly_units` of its non-festive weeks (`is_festive_week == 0`) among weeks `W-12` to `W-1`. Qualifies only if at least `4` non-blank such weeks exist; otherwise return `NaN`.
  * **Rule R3 (Festive ratio):** For each festive week `W` (`is_festive_week == 1`) of a qualifying SKU, `ratio = weekly_units / baseline(W)`.
  * **Rule R4 (Multiplier):** Mean R3 ratio grouped by `(category, festival_label)` over all qualifying SKUs and all festive weeks with `week_no <= origin`.

* **Constraints:**
  * Use only the columns listed above.
  * Never use any row with `week_no > origin` (no future data leakage).
  * Filter non-festive weeks with `is_festive_week == 0`, not `festival_label == ''`.
  * List assumptions instead of guessing when a value or rule is ambiguous.

* **Format:** Return a single Python function with a docstring, plus a compact summary table with columns `category`, `festival_label`, `multiplier`.

---

## D3: Reusable Prompt Library Entry

* **Name:** `festive-uplift-sql-and-python-check`

* **Use When:** Computing category- or SKU-level festival uplift ratios against a rolling non-festive baseline in SQLite or pandas.

* **Inputs:** `{clean_weekly_table}`, `{sku_master_table}`, `{calendar_table}`, `{target_festival_label}`, `{target_year}`, `{origin_week_no}`, `{baseline_window_weeks}`

* **Prompt:**
  Using only `{clean_weekly_table}`, `{sku_master_table}`, and `{calendar_table}`, compute the uplift for `{target_festival_label}` in `{target_year}` up to `{origin_week_no}`. Verify the exact `week_no` from `{calendar_table}` before filtering. Compute each baseline using only non-festive weeks (`is_festive_week = 0`) in the preceding `{baseline_window_weeks}` weeks before the target week. Use only the listed columns, state any assumptions instead of guessing, and return both the SQL/Python code and the verification row counts.

  
* **Check Before Sending:**
  1. Did I verify the exact `week_no` for `{target_festival_label}` in `{calendar_table}` (e.g., `Diwali` = `96`, not `Diwali run-up` = `95`)?
  2. Did I explicitly exclude festive weeks from the baseline with `is_festive_week = 0` (not `festival_label = ''`)?
  3. Am I reading from the cleaned table (`weekly_demand` / `clean_daily_sales`) rather than `raw_daily_sales` so duplicates, outliers, and dirty `sku_id` values are already fixed?
  4. Did I check that the `INNER JOIN` row count matches the expected rows (no silent drops from uncleaned keys)?
  5. Is the baseline window anchored immediately before the actual target week (`W-12` to `W-1`) with no leakage after `{origin_week_no}`?
  
* **Last Updated:** `2026-12-18`