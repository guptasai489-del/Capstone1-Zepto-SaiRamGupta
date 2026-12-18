# D2: AI Draft Audit (`ai/draft_audit.md`)

## Draft Query Run Output (Raw Tables)

```text
     category  diwali_week_units  base_units  uplift
    Beverages             3415.0      3036.0    1.12
Diyas & Decor             1905.0      1280.0    1.49
   Dry Fruits             1953.0      1192.0    1.64
       Snacks             4829.0      3545.0    1.36
      Staples             4112.0      4034.0    1.02
       Sweets             2362.0      1600.0    1.48

```

Defects Found & Proved

Defect 1: Wrong Diwali Week (week_no = 95 instead of 96)
Proof: Querying calendar for week_no IN (95, 96) returned:

week_no = 95 (2024-10-21): Diwali run-up

week_no = 96 (2024-10-28): Diwali

Fix: Filter the Diwali week using WHERE w.week_no = 96 (and shift the preceding 12-week baseline window to 84..95).


Defect 2: Festive Weeks Not Excluded from Baseline
Proof: Querying calendar for week_no BETWEEN 83 AND 94 AND is_festive_week = 1 returned 4 festive weeks inside the draft's baseline window:

86 (2024-08-19) — Raksha Bandhan

88 (2024-09-02) — Ganesh Chaturthi

92 (2024-09-30) — Navratri

93 (2024-10-07) — Navratri

Fix: Add AND is_festive_week = 0 inside the base CTE (never filter with festival_label = '' because blank labels are NULL in SQLite).


Defect 3: Silent INNER JOIN Drops Dirty sku_id Rows
Proof: raw_daily_sales has 30,374 rows, but INNER JOIN sku_master ON d.sku_id = s.sku_id returned only 28,225 rows — silently dropping 2,149 rows due to lowercase/trailing-space sku_id values.

Fix: Read from the cleaned Part A table weekly_demand (built from clean_daily_sales, where sku_id is stripped and uppercased).


Defect 4: Raw Uncleaned Sales Used (SUM(d.units_sold) instead of Cleaned R1 weekly_units)
Proof: raw_daily_sales contains 50 exact duplicate rows, 12 outlier entry errors (units_sold > 1000), and 254 blank units_sold rows (after Rule 4). Using SUM(d.units_sold) on raw data keeps duplicates/errors and under-counts weeks with blanks.

Fix: Use SUM(w.weekly_units) from Part A's weekly_demand table, which already applies A1 cleaning rules and R1 (7 × AVG(non-blank daily units)).


Defect 5: Misaligned 12-Week Baseline Window (83..94 instead of 84..95)
Proof: Because the draft targeted week_no = 95, it pulled weeks 83..94 for the baseline instead of the 12 weeks immediately before Diwali week 96 (84..95).

Fix: Change baseline filter to WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 0.

```sql


WITH wk AS (
    SELECT
        s.category,
        w.week_no,
        w.is_festive_week,
        SUM(w.weekly_units) AS units
    FROM weekly_demand w
    INNER JOIN sku_master s
        ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no, w.is_festive_week
),
base AS (
    SELECT
        category,
        AVG(units) AS base_units
    FROM wk
    WHERE week_no BETWEEN 84 AND 95
      AND is_festive_week = 0
    GROUP BY category
)
SELECT
    w.category,
    ROUND(w.units, 0) AS diwali_week_units,
    ROUND(b.base_units, 0) AS base_units,
    ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w
INNER JOIN base b
    ON w.category = b.category
WHERE w.week_no = 96
ORDER BY w.category;

```

## Before-and-After Uplift Comparison (2024 Diwali)

| Category | Draft Uplift (`week 95`, raw) | Corrected Uplift (`week 96`, cleaned) | Change |
| :--- | ---: | ---: | ---: |
| **Beverages** | 1.12 | 1.17 | +0.05 |
| **Diyas & Decor** | 1.49 | 3.22 | +1.73 |
| **Dry Fruits** | 1.64 | 2.27 | +0.63 |
| **Snacks** | 1.36 | 1.85 | +0.49 |
| **Staples** | 1.02 | 1.27 | +0.25 |
| **Sweets** | 1.48 | 2.46 | +0.98 |

Why they differ: The draft measured the softer Diwali run-up week (week_no = 95) instead of the actual Diwali peak (week_no = 96), inflated its baseline by leaving 4 festive weeks inside 83..94, and silently dropped 2,149 dirty sku_id rows via INNER JOIN on uncleaned data. Fixing those defects raises Diwali uplift sharply across every category, especially in festive-heavy categories like Diyas & Decor (1.49 to 3.22) and Sweets (1.48 to 2.46).