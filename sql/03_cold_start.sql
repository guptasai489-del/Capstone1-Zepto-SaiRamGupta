WITH non_festive_counts AS (
    SELECT
        s.sku_id,
        s.sku_name,
        s.category,
        s.launch_date,
        COUNT(CASE WHEN w.is_festive_week = 0 THEN 1 END) AS non_festive_weeks
    FROM sku_master s
    LEFT JOIN weekly_demand w
        ON s.sku_id = w.sku_id
       AND w.week_no BETWEEN 133 AND 144
    GROUP BY s.sku_id, s.sku_name, s.category, s.launch_date
)
SELECT
    sku_id,
    sku_name,
    category,
    launch_date,
    non_festive_weeks
FROM non_festive_counts
WHERE non_festive_weeks < 4
ORDER BY sku_id;