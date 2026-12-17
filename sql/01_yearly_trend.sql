-- How many babies are born in Spain each year, and is 2026 going up or down?
-- Full years 2016-2025, plus January-September of every year to compare 2026 fairly.
SELECT
    year(month)                                               AS year,
    sum(births)                                               AS births_full_year,
    sum(births) FILTER (WHERE month(month) <= 9)              AS births_jan_sep,
    count(*)                                                  AS months_available
FROM births
WHERE level = 'spain'
GROUP BY year
ORDER BY year;
