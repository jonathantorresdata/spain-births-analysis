-- Which regions lost the most births between 2016 and 2025?
WITH by_year AS (
    SELECT
        region,
        sum(births) FILTER (WHERE year(month) = 2016)         AS births_2016,
        sum(births) FILTER (WHERE year(month) = 2025)         AS births_2025
    FROM births
    WHERE level = 'region'
    GROUP BY region
)
SELECT
    region,
    births_2016,
    births_2025,
    births_2025 - births_2016                                 AS change,
    round(100.0 * (births_2025 - births_2016) / births_2016, 1) AS change_pct
FROM by_year
ORDER BY change_pct;
