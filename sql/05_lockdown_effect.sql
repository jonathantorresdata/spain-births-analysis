-- Did the March-2020 lockdown change births nine months later?
-- Each month of 2020-2021 compared with the average of the same month in 2017-2019.
WITH baseline AS (
    SELECT month(month) AS month_number, avg(births) AS avg_2017_2019
    FROM births
    WHERE level = 'spain' AND year(month) BETWEEN 2017 AND 2019
    GROUP BY month_number
)
SELECT
    b.month,
    b.births,
    round(base.avg_2017_2019, 0)                              AS avg_2017_2019,
    round(100.0 * (b.births - base.avg_2017_2019) / base.avg_2017_2019, 1) AS vs_baseline_pct
FROM births AS b
JOIN baseline AS base ON month(b.month) = base.month_number
WHERE b.level = 'spain'
  AND b.month BETWEEN DATE '2020-01-01' AND DATE '2021-12-01'
ORDER BY b.month;
