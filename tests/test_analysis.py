"""Data checks: the clean tables must add up before any conclusion is drawn from them."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from run_analysis import connect  # noqa: E402


@pytest.fixture(scope="module")
def con():
    return connect()


def one(con, sql):
    return con.sql(sql).fetchone()[0]


def test_every_month_has_a_number(con):
    assert one(con, "SELECT count(*) FROM births WHERE births IS NULL OR month IS NULL") == 0


def test_one_row_per_area_and_month(con):
    dupes = "SELECT count(*) FROM (SELECT level, region, province, month FROM births GROUP BY ALL HAVING count(*) > 1)"
    assert one(con, dupes) == 0


def test_provinces_add_up_to_their_region(con):
    sql = """
        SELECT count(*) FROM (SELECT region, month, births FROM births WHERE level = 'region') r
        JOIN (SELECT region, month, sum(births) AS b FROM births WHERE level = 'province' GROUP BY ALL) p
        USING (region, month) WHERE r.births <> p.b
    """
    assert one(con, sql) == 0


def test_spain_equals_regions_plus_non_resident_mothers(con):
    sql = """
        SELECT count(*) FROM (SELECT month, births FROM births WHERE level = 'spain') s
        JOIN (SELECT month, sum(births) AS b FROM births WHERE level = 'region' GROUP BY month) r USING (month)
        JOIN (SELECT month, births AS n FROM births_by_age
              WHERE area = 'Non-resident mother' AND mother_age = 'Todas las edades') x USING (month)
        WHERE s.births <> r.b + x.n
    """
    assert one(con, sql) == 0


def test_age_groups_add_up_to_the_total(con):
    sql = """
        SELECT count(*) FROM (SELECT month, births FROM births_by_age
                              WHERE area = 'Spain' AND mother_age = 'Todas las edades') t
        JOIN (SELECT month, sum(births) AS b FROM births_by_age
              WHERE area = 'Spain' AND mother_age <> 'Todas las edades' GROUP BY month) g USING (month)
        WHERE t.births <> g.b
    """
    assert one(con, sql) == 0


def test_both_files_agree_on_spain(con):
    sql = """
        SELECT count(*) FROM (SELECT month, births FROM births WHERE level = 'spain') a
        JOIN (SELECT month, births AS b FROM births_by_age
              WHERE area = 'Spain' AND mother_age = 'Todas las edades') b USING (month)
        WHERE a.births <> b.b
    """
    assert one(con, sql) == 0
