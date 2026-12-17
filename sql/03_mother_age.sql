-- Are mothers getting older? Share of births by mother's age, Spain, complete years.
WITH yearly AS (
    SELECT
        year(month)                                           AS year,
        sum(births) FILTER (WHERE mother_age = 'Todas las edades') AS total,
        sum(births) FILTER (WHERE mother_age IN ('De 35 a 39 años', 'De 40 a 44 años',
                                                 'De 45 a 49 años', '50 y más años')) AS age_35_plus,
        sum(births) FILTER (WHERE mother_age IN ('De 40 a 44 años', 'De 45 a 49 años',
                                                 '50 y más años'))                    AS age_40_plus,
        sum(births) FILTER (WHERE mother_age IN ('Menos de 15 años', 'De 15 a 19 años')) AS under_20
    FROM births_by_age
    WHERE area = 'Spain'
      AND year(month) BETWEEN 2013 AND 2025
    GROUP BY year
)
SELECT
    year,
    total,
    round(100.0 * age_35_plus / total, 1)                     AS pct_35_plus,
    round(100.0 * age_40_plus / total, 1)                     AS pct_40_plus,
    round(100.0 * under_20 / total, 1)                        AS pct_under_20
FROM yearly
ORDER BY year;
