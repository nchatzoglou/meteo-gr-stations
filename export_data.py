"""Append or write CSV / Excel exports per station."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from scraper import StationReading, reading_to_row_dict

EXPORT_COLUMNS = [
    "station_id",
    "station_name",
    "source_url",
    "observation_time",
    "temperature_c",
    "humidity_pct",
    "dew_point_c",
    "wind",
    "wind_speed",
    "wind_direction",
    "barometer_hpa",
    "today_rain_mm",
    "rain_rate_mm_h",
    "storm_total_mm",
    "monthly_rain_mm",
    "yearly_rain_mm",
    "wind_chill_c",
    "heat_index_c",
    "sunrise",
    "sunset",
    "high_temperature",
    "high_temperature_time",
    "low_temperature",
    "low_temperature_time",
    "high_humidity",
    "high_humidity_time",
    "low_humidity",
    "low_humidity_time",
    "high_dew_point",
    "high_dew_point_time",
    "low_dew_point",
    "low_dew_point_time",
    "high_barometer",
    "high_barometer_time",
    "low_barometer",
    "low_barometer_time",
    "high_wind_gust",
    "high_wind_gust_time",
    "high_rain_rate",
    "high_rain_rate_time",
    "low_wind_chill",
    "low_wind_chill_time",
    "high_heat_index",
    "high_heat_index_time",
]


def reading_to_dataframe_row(r: StationReading) -> pd.DataFrame:
    d = reading_to_row_dict(r)
    row = {c: d.get(c) for c in EXPORT_COLUMNS}
    return pd.DataFrame([row])


def append_csv(reading: StationReading, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{reading.station_id}.csv"
    df_new = reading_to_dataframe_row(reading)
    
    if path.exists():
        existing = pd.read_csv(path, encoding="utf-8-sig")
        # Check if this exact observation time is already present
        if not existing.empty and "observation_time" in existing.columns:
            if reading.observation_time in existing["observation_time"].values:
                return path # Skip append
        df_new.to_csv(path, mode="a", header=False, index=False, encoding="utf-8-sig")
    else:
        df_new.to_csv(path, mode="w", header=True, index=False, encoding="utf-8-sig")
    
    return path


def write_excel_snapshot(reading: StationReading, out_dir: Path) -> Path:
    """One workbook per station; appends a new row to the first sheet."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{reading.station_id}.xlsx"
    df_new = reading_to_dataframe_row(reading)
    if path.exists():
        existing = pd.read_excel(path, sheet_name=0)
        # Check if this exact observation time is already present
        if not existing.empty and "observation_time" in existing.columns:
            if reading.observation_time in existing["observation_time"].values:
                return path # Skip append
        df_out = pd.concat([existing, df_new], ignore_index=True)
    else:
        df_out = df_new
    df_out.to_excel(path, sheet_name="readings", index=False, engine="openpyxl")
    return path


def export_reading(
    reading: StationReading,
    out_dir: Path,
    *,
    csv_: bool = True,
    excel: bool = False,
) -> list[Path]:
    paths: list[Path] = []
    if csv_:
        paths.append(append_csv(reading, out_dir))
    if excel:
        paths.append(write_excel_snapshot(reading, out_dir))
    return paths
