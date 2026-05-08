"""
Collect readings from configured penteli.meteo.gr stations.

Usage:
  python collect.py                    # all stations -> CSV in ./data
  python collect.py --excel          # also update .xlsx per station
  python collect.py --url URL --id myid --name "My Station"
  python collect.py --add-station URL [--id slug] [--name "Label"]
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path

from export_data import export_reading
from scraper import scrape_station


def load_stations(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_stations(path: Path, stations: list[dict]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(stations, f, ensure_ascii=False, indent=2)
        f.write("\n")


def station_by_url(stations: list[dict], url: str) -> dict | None:
    u = url.rstrip("/")
    for s in stations:
        if str(s.get("url", "")).rstrip("/") == u:
            return s
    return None


def main() -> int:
    root = Path(__file__).resolve().parent
    default_config = root / "stations.json"
    default_out = root / "data"

    p = argparse.ArgumentParser(description="Meteo.gr station collector")
    p.add_argument("--config", type=Path, default=default_config, help="stations.json")
    p.add_argument(
        "--out",
        type=Path,
        default=default_out,
        help=(
            "output directory (use your OneDrive folder, e.g. "
            "C:\\Users\\YOU\\OneDrive\\MeteoData, to sync CSV/Excel to the cloud)"
        ),
    )
    p.add_argument("--excel", action="store_true", help="also write/update Excel per station")
    p.add_argument("--url", type=str, help="scrape a single URL instead of config file")
    p.add_argument("--id", type=str, help="station id slug for --url")
    p.add_argument("--name", type=str, help="display name for --url")
    p.add_argument(
        "--add-station",
        type=str,
        metavar="URL",
        help="add URL to stations.json then exit (no scrape)",
    )
    p.add_argument("--add-id", type=str, help="id slug when using --add-station")
    p.add_argument("--add-name", type=str, help="name when using --add-station")
    args = p.parse_args()

    if args.add_station:
        stations = load_stations(args.config)
        url = args.add_station.strip()
        if station_by_url(stations, url):
            print("Station URL already in config.", file=sys.stderr)
            return 1
        from scraper import _slug_from_url

        sid = (args.add_id or _slug_from_url(url)).strip()
        entry = {"id": sid, "name": (args.add_name or sid), "url": url}
        stations.append(entry)
        save_stations(args.config, stations)
        print(f"Added station {sid!r} to {args.config}")
        return 0

    if args.url:
        tasks = [
            {
                "id": args.id,
                "name": args.name,
                "url": args.url.strip(),
            }
        ]
    else:
        tasks = load_stations(args.config)
        if not tasks:
            print("No stations in config. Use --add-station or edit stations.json.", file=sys.stderr)
            return 1

    errors = 0
    for t in tasks:
        url = t["url"]
        sid = t.get("id")
        name = t.get("name")
        try:
            reading = scrape_station(url, station_id=sid, name=name)
            paths = export_reading(
                reading, args.out, csv_=True, excel=args.excel
            )
            for path in paths:
                print(f"OK {reading.station_id}: {path}")
        except Exception as e:
            traceback.print_exc(file=sys.stderr)
            print(f"FAIL {url}: {e}", file=sys.stderr)
            errors += 1

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
