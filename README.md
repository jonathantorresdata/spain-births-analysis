# Spain's births: fewer babies, older mothers, and a September peak

![Summary](docs/img/summary.png)

**Question:** how many babies are born in Spain, when, and to whom? And what does it mean for a business or a public service that plans around births (maternity wards, nurseries, baby products)?

**Data:** INE, *Estimación Mensual de Nacimientos* (monthly birth estimates), tables [46682](https://www.ine.es/jaxiT3/Tabla.htm?t=46682) and [46678](https://www.ine.es/jaxiT3/Tabla.htm?t=46678). Monthly births from January 2016 to September 2026 (by mother's age from 2013) for Spain, its 19 regions and 52 provinces. 2026 figures are provisional.

## Key findings

| # | Finding | Number |
|---|---|---|
| 1 | Births fell every year from 2016 to 2024 | 410,583 → 318,005 (**-22.5%**) |
| 2 | 2025 is the first year with more births | **+1.2%** vs 2024; January-September 2026 is **+1.4%** vs the same months of 2025 |
| 3 | September is the busiest month, December the quietest | **1,013** vs **920** births per day (+10.1%) |
| 4 | Nine months after the March-2020 lockdown, births dropped sharply | January 2021: **-24.9%** vs the 2017-2019 average for January (the normal trend was -5% to -10%) |
| 5 | Mothers are older | Babies with a mother aged 40+: **6.8%** (2013) → **10.3%** (2025). Mothers aged 35+ now account for **40%** of births |
| 6 | Every region has fewer births than in 2016 | From **-14.6%** (Comunitat Valenciana) to **-30.0%** (Cantabria); Ceuta and Melilla fell even more |

## Recommendations

1. **Plan maternity staff by births per day, not per month.** July to October need about 6-10% more capacity per day than December or April.
2. **Treat 2025-2026 as a stabilisation, not a recovery.** Two small rises (+1.2%, +1.4%) do not undo a 22% fall; keep capacity plans flat and review each year.
3. **Adapt services to older mothers.** One baby in ten now has a mother aged 40 or over, a group that needs more prenatal follow-up.
4. **Regional plans should differ.** Northern regions (Cantabria, Galicia, Asturias, País Vasco) lost 27-30% of births; Valencia, the Balearic Islands and Madrid lost 15-17%.

## How it was solved

1. **Download** the two INE tables with an idempotent script (`scripts/download_data.py`).
2. **Clean** in SQL (`sql/00_births.sql`): one row per area and month, numbers written as `34.490` turned into integers, periods like `2016M01` turned into real dates.
3. **Check before concluding** (`tests/`, 6 checks): provinces add up to their region, age groups add up to the total, both files agree.
4. **Answer each question with one query** (`sql/01` to `sql/05`) and save the results in `outputs/`.
5. **Chart and write** the findings (`analysis/run_analysis.py`).

### Two traps found on the way

**1. The national total is not the sum of the regions.** Spain had about 150 more births per month than its 19 regions added together. The age file explained why: those babies have a **mother who does not live in Spain**. The check `test_spain_equals_regions_plus_non_resident_mothers` now proves the gap is exactly that, every month.

**2. "Which month has the most births?" depends on how you count.** By monthly total, October comes first and February last. But February has 28 days. Per day, February is 7th, and **September** is the real peak:

```sql
SELECT
    month_number,
    round(avg(births), 0)                          AS avg_births_per_month,
    round(sum(births) / sum(days_in_month), 1)     AS births_per_day,
    rank() OVER (ORDER BY avg(births) DESC)        AS rank_by_month_total,
    rank() OVER (ORDER BY sum(births) / sum(days_in_month) DESC) AS rank_per_day
FROM monthly
GROUP BY month_number;
```

## Charts

| | |
|---|---|
| ![Yearly](docs/img/01_yearly.png) | ![Per day](docs/img/02_per_day.png) |
| ![Mother age](docs/img/03_mother_age.png) | ![Lockdown](docs/img/05_lockdown.png) |

![Regions](docs/img/04_regions.png)

## Limits

- These are INE *estimates* from civil registers; final figures can change slightly, especially for 2026.
- The lockdown comparison uses 2017-2019 as the baseline, while births were already falling, so part of the 2020-2021 drop is the normal trend.
- Births are counted where the mother lives, not where the baby is born.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_data.py
python analysis/run_analysis.py
pytest -q
```

Stack: SQL (DuckDB), Python (pandas, matplotlib), pytest.
