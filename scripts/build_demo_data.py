"""Build demo/data.json from the cleaned master CSV.

Reads the canonical processed dataset, attaches readable country names,
rounds floats, drops nulls, and writes a compact JSON for the static
demo (demo/index.html). Re-run this whenever the CSV is regenerated.

Usage:
    python3 scripts/build_demo_data.py
"""

import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.country_names import code_to_name  # noqa: E402

CSV_PATH = PROJECT_ROOT / "data" / "processed" / "Master_EconDev_PoliticalIndicators_cleaned.csv"
OUT_PATH = PROJECT_ROOT / "demo" / "data.json"

# Columns the static demo needs. Keeping this slim keeps data.json small.
KEEP_COLS = [
    "country_code", "country_name", "year",
    "imf_gdp_usd_bn", "imf_gdp_growth_pct",
    "imf_inflation_pct", "imf_unemployment_pct",
    "wgi_govt_effectiveness", "wgi_rule_of_law",
    "vdem_liberal_democracy", "polity_score", "polity_durable",
    "fh_status", "fh_total_score",
]

FLOAT_COLS = [
    "imf_gdp_usd_bn", "imf_gdp_growth_pct", "imf_inflation_pct",
    "imf_unemployment_pct", "wgi_govt_effectiveness", "wgi_rule_of_law",
    "vdem_liberal_democracy", "polity_score", "polity_durable", "fh_total_score",
]

# IMF regional aggregates and codes with data collisions — excluded from demo rankings.
# MAE is a Polity5 code that collided with an IMF Middle East aggregate in the master CSV;
# real Mauritius is MUS and has complete data.
EXCLUDE_CODES = {
    "AFQ", "APQ", "AZQ", "CAQ", "CBQ", "CMQ", "EAQ", "EDE", "EEQ", "EUQ",
    "MAE", "MEQ", "NAQ", "NMQ", "OAE", "OAQ", "PIQ", "SAQ", "SEQ", "SMQ",
    "SSA", "SSQ", "SSU", "WEQ", "WHQ",
}


def main() -> None:
    if not CSV_PATH.exists():
        sys.exit(f"CSV not found: {CSV_PATH}")

    df = pd.read_csv(CSV_PATH)
    df = df[~df["country_code"].isin(EXCLUDE_CODES)]
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("int64")
    df["country_name"] = df["country_code"].map(code_to_name)
    df = df[KEEP_COLS].copy()

    for col in FLOAT_COLS:
        df[col] = df[col].round(3)

    records = []
    for row in df.to_dict(orient="records"):
        compact = {
            k: v for k, v in row.items()
            if v is not None and not (isinstance(v, float) and pd.isna(v))
        }
        records.append(compact)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w") as f:
        json.dump(records, f, separators=(",", ":"), default=str)

    size_kb = OUT_PATH.stat().st_size / 1024
    print(f"✓ Wrote {OUT_PATH.relative_to(PROJECT_ROOT)}")
    print(f"  {len(records):,} rows, {size_kb:.1f} KB")


if __name__ == "__main__":
    main()
