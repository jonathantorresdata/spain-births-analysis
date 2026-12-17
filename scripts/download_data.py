"""Download the INE monthly births tables (Estimación Mensual de Nacimientos) into data/raw/.

Source: Instituto Nacional de Estadística (INE), operation EMN.
- 46682: births per month, Spain, regions and provinces.
- 46678: births per month by mother's age group and sex of the baby, Spain and regions.
Idempotent: existing files are skipped unless --force is given.
"""

import argparse
import sys
import urllib.request
from pathlib import Path

BASE = "https://www.ine.es/jaxiT3/files/t/es/csv_bdsc"
FILES = {
    "births_by_province.csv": f"{BASE}/46682.csv",
    "births_by_mother_age.csv": f"{BASE}/46678.csv",
}
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="download again even if the file exists")
    args = parser.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        target = RAW / name
        if target.exists() and not args.force:
            print(f"skip {name} (already there)")
            continue
        try:
            urllib.request.urlretrieve(url, target)
        except OSError as exc:
            print(f"ERROR downloading {name}: {exc}", file=sys.stderr)
            return 1
        print(f"saved {name} ({target.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
