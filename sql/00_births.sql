-- Clean monthly births tables from the two INE files.
-- Grain of births: one row per area (Spain, region or province) and month.
-- Grain of births_by_age: one row per area (Spain or region), mother's age group and month.
CREATE OR REPLACE TABLE births AS
SELECT
    CASE
        WHEN "Provincias" IS NOT NULL THEN 'province'
        WHEN "Comunidades y Ciudades Autónomas" IS NOT NULL THEN 'region'
        ELSE 'spain'
    END                                                        AS level,
    regexp_replace("Comunidades y Ciudades Autónomas", '^\d+ ', '') AS region,
    regexp_replace("Provincias", '^\d+ ', '')                       AS province,
    make_date(CAST(left("Periodo", 4) AS INTEGER),
              CAST(right("Periodo", 2) AS INTEGER), 1)         AS month,
    TRY_CAST(replace("Total", '.', '') AS INTEGER)                 AS births
FROM read_csv('data/raw/births_by_province.csv', delim = ';', header = true, all_varchar = true)
WHERE "Tipo de dato" = 'Dato base';

CREATE OR REPLACE TABLE births_by_age AS
SELECT
    CASE
        WHEN "Total Nacional" = 'No residente' THEN 'Non-resident mother'
        ELSE coalesce(regexp_replace("Comunidades y Ciudades Autónomas", '^\d+ ', ''), 'Spain')
    END                                                        AS area,
    "Edad de la madre"                                         AS mother_age,
    make_date(CAST(left("Periodo", 4) AS INTEGER),
              CAST(right("Periodo", 2) AS INTEGER), 1)         AS month,
    TRY_CAST(replace("Total", '.', '') AS INTEGER)                 AS births
FROM read_csv('data/raw/births_by_mother_age.csv', delim = ';', header = true, all_varchar = true)
WHERE "Tipo de dato" = 'Dato base'
  AND "Sexo del nacido" = 'Total'
  AND TRY_CAST(replace("Total", '.', '') AS INTEGER) IS NOT NULL;
