"""BDG2 input contracts and report output."""
import csv
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/processed")
REPORTS = Path("reports/preprocessing")
FILES = ("electricity", "electricity_cleaned", "weather", "metadata")
WEATHER = ["airTemperature", "cloudCoverage", "dewTemperature", "precipDepth1HR",
           "precipDepth6HR", "seaLvlPressure", "windDirection", "windSpeed"]
META = ["building_id", "site_id", "timezone", "primaryspaceusage", "sqm", "electricity"]
FORMAT = "%Y-%m-%d %H:%M:%S"


def check_inputs(root=RAW):
    missing = [str(root / f"{name}.csv") for name in FILES
               if not (root / f"{name}.csv").is_file()]
    if missing:
        raise FileNotFoundError(", ".join(missing))


def read_table(name, root=RAW):
    if name not in FILES:
        raise ValueError(name)
    path = root / f"{name}.csv"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream))
    if len(set(header)) != len(header) or any(not h.strip() for h in header):
        raise ValueError(f"{path}: repeated or empty column")
    required = {"metadata": META, "weather": ["timestamp", "site_id", *WEATHER]}
    missing = set(required.get(name, ["timestamp"])) - set(header)
    if missing or len(header) < 2:
        raise ValueError(f"{path}: invalid schema, missing {sorted(missing)}")
    # Preserve literal categories such as 'None' in leed_level.
    return pd.read_csv(path, keep_default_na=False, na_values=[""], low_memory=False)


def timestamps(values):
    return pd.to_datetime(values, format=FORMAT, errors="coerce")


def report(name, lines):
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
