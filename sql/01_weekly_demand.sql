

SELECT
    d.sku_id,
    c.week_no,
    c.week_start,
    c.is_festive_week,
    c.festival_label,
    7.0 * AVG(d.units_sold) AS weekly_units,
    d.price_inr
FROM
clean_daily_sales d
JOIN
calendar c
ON d.sale_date = c.date
GROUP BY d.sku_id, c.week_no, c.week_start, c.is_festive_week, c.festival_label, d.price_inr
ORDER BY d.sku_id, c.week_no;
