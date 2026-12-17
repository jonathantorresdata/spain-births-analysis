"""Run every query in sql/, save each result to outputs/ and draw the charts in docs/img/.

Usage: python analysis/run_analysis.py
"""

from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SQL, OUT, IMG = ROOT / "sql", ROOT / "outputs", ROOT / "docs" / "img"

PLUM, MUSTARD, PAPER, INK, GREY = "#5B3A6B", "#E0A526", "#FAF7F2", "#222222", "#C9C2CF"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def connect() -> duckdb.DuckDBPyConnection:
    """Open an in-memory database with the clean births tables (paths relative to the project)."""
    con = duckdb.connect()
    con.execute(f"SET file_search_path = '{ROOT}'")
    con.execute((SQL / "00_births.sql").read_text())
    return con


def run_queries(con) -> dict:
    """Run each numbered query and save it as CSV."""
    results = {}
    OUT.mkdir(exist_ok=True)
    for path in sorted(SQL.glob("0[1-9]_*.sql")):
        df = con.sql(path.read_text()).df()
        df.to_csv(OUT / f"{path.stem}.csv", index=False)
        results[path.stem] = df
    return results


def style(ax, title):
    ax.set_facecolor(PAPER)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK, pad=10)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(GREY)
    ax.spines["bottom"].set_color(GREY)
    ax.tick_params(colors=INK)


def chart_yearly(ax, df):
    full = df[df["months_available"] == 12]
    colors = [MUSTARD if y == 2025 else PLUM for y in full["year"]]
    ax.bar(full["year"], full["births_full_year"] / 1000, color=colors)
    for y, v in zip(full["year"], full["births_full_year"] / 1000):
        ax.text(y, v + 4, f"{v:.0f}k", ha="center", fontsize=9, color=INK)
    ax.set_ylim(0, 450)
    ax.set_xticks(full["year"], [str(y)[2:] for y in full["year"]])
    ax.set_ylabel("Births per year (thousands)")
    style(ax, "Births per year: -22% since 2016, first rise in 2025")


def chart_per_day(ax, df):
    ax.plot(df["month_number"], df["births_per_day"], color=PLUM, lw=3, marker="o", ms=8)
    top = df.loc[df["births_per_day"].idxmax()]
    low = df.loc[df["births_per_day"].idxmin()]
    for row, offset in ((top, 10), (low, -18)):
        ax.plot(row["month_number"], row["births_per_day"], "o", ms=12, color=MUSTARD)
        ax.text(row["month_number"], row["births_per_day"] + offset, f'{row["births_per_day"]:.0f}/day',
                ha="center", fontweight="bold", color=INK)
    ax.set_xticks(range(1, 13), [m[0] for m in MONTHS])
    ax.set_ylim(880, 1040)
    ax.set_ylabel("Average births per day")
    style(ax, "September is the busiest month (per day)")


def chart_mother_age(ax, df):
    ax.plot(df["year"], df["pct_40_plus"], color=PLUM, lw=3, marker="o", label="Mother 40+")
    ax.plot(df["year"], df["pct_under_20"], color=MUSTARD, lw=3, marker="o", label="Mother under 20")
    ax.set_ylim(0, 13)
    ax.set_ylabel("% of births")
    ax.legend(frameon=False)
    style(ax, "One in ten babies has a mother aged 40+")


def chart_regions(ax, df):
    df = df.sort_values("change_pct", ascending=False)
    colors = [MUSTARD if r == "Comunitat Valenciana" else PLUM for r in df["region"]]
    ax.barh(df["region"], df["change_pct"], color=colors)
    for y, v in enumerate(df["change_pct"]):
        ax.text(v + 0.8, y, f"{v:.0f}%", va="center", ha="left", fontsize=9, color="white", fontweight="bold")
    ax.set_xlim(-55, 0)
    ax.set_xlabel("Change in births, 2016 to 2025")
    style(ax, "Every region has fewer births")


def chart_lockdown(ax, df):
    colors = [MUSTARD if v <= -20 else PLUM for v in df["vs_baseline_pct"]]
    ax.bar(range(len(df)), df["vs_baseline_pct"], color=colors)
    ax.set_xticks(range(0, len(df), 6), [d.strftime("%b %Y") for d in df["month"]][::6])
    ax.axhline(0, color=GREY)
    ax.set_ylabel("% vs same month 2017-2019")
    style(ax, "Nine months after lockdown: -25%")


SINGLE = [
    ("01_yearly", chart_yearly, "01_yearly_trend"),
    ("02_per_day", chart_per_day, "02_seasonality_per_day"),
    ("03_mother_age", chart_mother_age, "03_mother_age"),
    ("04_regions", chart_regions, "04_regions_change"),
    ("05_lockdown", chart_lockdown, "05_lockdown_effect"),
]


def draw(results):
    IMG.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 11, "figure.facecolor": PAPER})
    for name, fn, key in SINGLE:
        fig, ax = plt.subplots(figsize=(8, 6 if name == "04_regions" else 4.5))
        fn(ax, results[key])
        fig.tight_layout()
        fig.savefig(IMG / f"{name}.png", dpi=150)
        plt.close(fig)

    # Summary image (4:5, LinkedIn friendly)
    fig, axes = plt.subplots(2, 2, figsize=(12, 15))
    yearly = results["01_yearly_trend"].set_index("year")
    drop = 100 * (yearly.loc[2025, "births_full_year"] / yearly.loc[2016, "births_full_year"] - 1)
    fig.suptitle(f"Spain has {abs(drop):.0f}% fewer babies than in 2016",
                 x=0.06, ha="left", fontsize=24, fontweight="bold", color=INK, y=0.98)
    fig.text(0.06, 0.945, f"{yearly.loc[2016, 'births_full_year']:,.0f} births in 2016 vs "
             f"{yearly.loc[2025, 'births_full_year']:,.0f} in 2025. Source: INE, monthly birth estimates.",
             fontsize=12, color=INK)
    for ax, idx in zip(axes.flat, (0, 1, 4, 3)):
        _, fn, key = SINGLE[idx]
        fn(ax, results[key])
    fig.tight_layout(rect=(0.03, 0.02, 0.97, 0.93))
    fig.savefig(IMG / "summary.png", dpi=110)
    plt.close(fig)


def main() -> int:
    results = run_queries(connect())
    draw(results)
    for name, df in results.items():
        print(f"\n== {name}\n{df.to_string(index=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
