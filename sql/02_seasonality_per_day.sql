-- Which month has the most births? Months have different lengths,
-- so compare births PER DAY, not births per month (2016-2025, complete years).
WITH monthly AS (
    SELECT
        month(month)                                          AS month_number,
        births,
        day(last_day(month))                                  AS days_in_month
    FROM births
    WHERE level = 'spain'
      AND year(month) BETWEEN 2016 AND 2025
)
SELECT
    month_number,
    round(avg(births), 0)                                     AS avg_births_per_month,
    round(sum(births) / sum(days_in_month), 1)                AS births_per_day,
    rank() OVER (ORDER BY avg(births) DESC)                   AS rank_by_month_total,
    rank() OVER (ORDER BY sum(births) / sum(days_in_month) DESC) AS rank_per_day
FROM monthly
GROUP BY month_number
ORDER BY month_number;
