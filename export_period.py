"""
Build a CSV/Excel export for a date range from locally archived station files.

The penteli.meteo.gr pages only show *current* conditions plus *today's* highs/lows.
Long-term history is not included in those pages; this tool filters rows you have
already saved with `collect.py` (one snapshot per run). For official past data,
use https://meteosearch.meteo.gr/ (linked from each station page).

Usage:
  python export_period.py --from 2026-04-01 --to 2026-05-02 --out exports/apr_may.csv
  python export_period.py --from 01/04/2026 --to 02/05/2026 --excel
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def parse_cli_date(s: str) -> pd.Timestamp:
    s = s.strip()
    for dayfirst in (True, False):
        ts = pd.to_datetime(s, dayfirst=dayfirst, errors="coerce")
        if pd.notna(ts):
            return ts.normalize()
    raise ValueError(f"Unrecognised date: {s!r}")


def load_archive_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8-sig")
    if "observation_time" not in df.columns:
        raise ValueError(f"No observation_time column in {path}")
    dt = pd.to_datetime(df["observation_time"], dayfirst=True, errors="coerce")
    df = df.assign(_dt=dt)
    return df


def main() -> int:
    root = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description="Export archived readings for a period")
    p.add_argument("--data", type=Path, default=root / "data", help="folder with station CSVs")
    p.add_argument("--from", dest="date_from", required=True, help="start date (inclusive)")
    p.add_argument("--to", dest="date_to", required=True, help="end date (inclusive)")
    p.add_argument("--out", type=Path, help="output CSV path (default: data/period_export.csv)")
    p.add_argument("--excel", action="store_true", help="also write .xlsx next to CSV")
    args = p.parse_args()

    start = parse_cli_date(args.date_from).date()
    end = parse_cli_date(args.date_to).date()
    if end < start:
        raise SystemExit("--to must be on or after --from")

    out_csv = args.out or (args.data / "period_export.csv")
    out_csv = out_csv.resolve()
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    frames: list[pd.DataFrame] = []
    for csv_path in sorted(args.data.glob("*.csv")):
        if csv_path.name == "period_export.csv":
            continue
        df = load_archive_csv(csv_path)
        day = df["_dt"].dt.date
        mask = (day >= start) & (day <= end)
        sub = df.loc[mask].drop(columns=["_dt"], errors="ignore")
        if not sub.empty:
            frames.append(sub)

    if not frames:
        print("No rows in range. Run collect.py on more days first, or widen the dates.")
        return 1

    merged = pd.concat(frames, ignore_index=True)
    merged.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(merged)} rows to {out_csv}")

    if args.excel:
        xlsx = out_csv.with_suffix(".xlsx")
        merged.to_excel(xlsx, sheet_name="period", index=False, engine="openpyxl")
        print(f"Wrote {xlsx}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
