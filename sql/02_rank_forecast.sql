WITH sku_4w AS (
    SELECT
        s.category,
        f.sku_id,
        s.sku_name,
        SUM(f.forecast_units) AS total_units,
        SUM(f.value_inr) AS total_value_inr
    FROM forecast_next4w f
    JOIN sku_master s
        ON f.sku_id = s.sku_id
    GROUP BY s.category, f.sku_id, s.sku_name
),
ranked AS (
    SELECT
        category,
        RANK() OVER (
            PARTITION BY category
            ORDER BY total_value_inr DESC
        ) AS category_rank,
        sku_id,
        sku_name,
        total_units,
        total_value_inr,
        100.0 * total_value_inr / SUM(total_value_inr) OVER (PARTITION BY category) AS category_share_pct
    FROM sku_4w
)
SELECT
    category,
    category_rank,
    sku_id,
    sku_name,
    total_units,
    total_value_inr,
    category_share_pct
FROM ranked
WHERE category_rank <= 3
ORDER BY category, category_rank;