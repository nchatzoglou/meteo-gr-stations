"""
Fetch and parse penteli.meteo.gr station pages.
The server returns 403 without a browser-like User-Agent.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlparse

import certifi
import requests
import urllib3
from bs4 import BeautifulSoup

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.9,el;q=0.8",
}


@dataclass
class StationReading:
    """Flat record matching export columns."""

    station_id: str
    station_name: str
    source_url: str
    observation_time: str | None = None
    temperature_c: str | None = None
    humidity_pct: str | None = None
    dew_point_c: str | None = None
    wind: str | None = None
    wind_speed: str | None = None
    wind_direction: str | None = None
    barometer_hpa: str | None = None
    today_rain_mm: str | None = None
    rain_rate_mm_h: str | None = None
    storm_total_mm: str | None = None
    monthly_rain_mm: str | None = None
    yearly_rain_mm: str | None = None
    wind_chill_c: str | None = None
    heat_index_c: str | None = None
    sunrise: str | None = None
    sunset: str | None = None
    high_temperature: str | None = None
    high_temperature_time: str | None = None
    low_temperature: str | None = None
    low_temperature_time: str | None = None
    high_humidity: str | None = None
    high_humidity_time: str | None = None
    low_humidity: str | None = None
    low_humidity_time: str | None = None
    high_dew_point: str | None = None
    high_dew_point_time: str | None = None
    low_dew_point: str | None = None
    low_dew_point_time: str | None = None
    high_barometer: str | None = None
    high_barometer_time: str | None = None
    low_barometer: str | None = None
    low_barometer_time: str | None = None
    high_wind_gust: str | None = None
    high_wind_gust_time: str | None = None
    high_rain_rate: str | None = None
    high_rain_rate_time: str | None = None
    low_wind_chill: str | None = None
    low_wind_chill_time: str | None = None
    high_heat_index: str | None = None
    high_heat_index_time: str | None = None
    raw_labels: dict[str, str] = field(default_factory=dict)


def _slug_from_url(url: str) -> str:
    path = urlparse(url).path.rstrip("/")
    return path.split("/")[-1] or "station"


def _first_english_label(lleft) -> str:
    spans = lleft.find_all("span", recursive=False)
    if not spans:
        return (lleft.get_text(separator=" ", strip=True) or "").split()[0]
    return spans[0].get_text(strip=True)


def _split_value_time(s: str) -> tuple[str, str | None]:
    s = (s or "").strip()
    m = re.match(r"^(.+?)\s+at\s+(\d{1,2}:\d{2})\s*$", s, re.I)
    if m:
        return m.group(1).strip(), m.group(2)
    return s, None


def _parse_wind_combined(wind_text: str | None) -> tuple[str | None, str | None]:
    if not wind_text:
        return None, None
    t = wind_text.strip()
    m = re.match(r"^(.+?)\s+at\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)\s*$", t)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return t, None


def _station_display_name(soup: BeautifulSoup) -> str | None:
    el = soup.select_one("span.station_name b")
    if el:
        return el.get_text(strip=True)
    return None


def fetch_station_html(url: str, timeout: float = 30.0) -> str:
    kwargs = {"headers": DEFAULT_HEADERS, "timeout": timeout}
    try:
        r = requests.get(url, verify=certifi.where(), **kwargs)
        r.raise_for_status()
        r.encoding = "utf-8"  # force UTF-8 so Greek characters are decoded correctly
        return r.text
    except requests.exceptions.SSLError:
        r = requests.get(url, verify=False, **kwargs)
        r.raise_for_status()
        r.encoding = "utf-8"  # force UTF-8 so Greek characters are decoded correctly
        return r.text


def parse_station_page(
    html: str, station_id: str | None, url: str, fallback_name: str | None = None
) -> StationReading:
    soup = BeautifulSoup(html, "html.parser")
    sid = station_id or _slug_from_url(url)
    name = _station_display_name(soup) or fallback_name or sid

    reading = StationReading(station_id=sid, station_name=name, source_url=url)

    realtime = soup.select_one("div.col_sub.dist.boxshadow.realtime")
    if realtime:
        headline = realtime.select_one("div.headline")
        if headline:
            spans = headline.find_all("span")
            if len(spans) >= 2:
                reading.observation_time = spans[-1].get_text(strip=True)

        for line in realtime.select("div.line"):
            lleft, lright = line.select_one("div.lleft"), line.select_one("div.lright")
            if not lleft or not lright:
                continue
            label = _first_english_label(lleft)
            val = lright.get_text(separator=" ", strip=True)
            reading.raw_labels[label] = val
            _assign_realtime(reading, label, val)

    hilows = soup.select_one("div.col_sub.dist.boxshadow.hilows")
    if hilows:
        for line in hilows.select("div.line"):
            lleft, lright = line.select_one("div.lleft"), line.select_one("div.lright")
            if not lleft or not lright:
                continue
            labels = [s.get_text(strip=True) for s in lleft.find_all("span")]
            values = [s.get_text(strip=True) for s in lright.find_all("span")]
            if not values:
                values = [lright.get_text(separator=" ", strip=True)]

            if len(labels) >= 2 and len(values) >= 2:
                _assign_hilo_pair(
                    reading, labels[0], values[0], labels[1], values[1]
                )
            elif len(labels) == 1 and values:
                _assign_hilo_single(reading, labels[0], values[0])

    return reading


def _assign_realtime(r: StationReading, label: str, val: str) -> None:
    if label == "Temperature":
        r.temperature_c = val
    elif label == "Humidity":
        r.humidity_pct = val
    elif label == "Dew Point":
        r.dew_point_c = val
    elif label == "Wind":
        r.wind = val
        r.wind_speed, r.wind_direction = _parse_wind_combined(val)
    elif label == "Barometer":
        r.barometer_hpa = val
    elif label == "Today's Rain":
        r.today_rain_mm = val
    elif label == "Rain Rate":
        r.rain_rate_mm_h = val
    elif label == "Storm Total":
        r.storm_total_mm = val
    elif label == "Monthly Rain":
        r.monthly_rain_mm = val
    elif label == "Yearly Rain":
        r.yearly_rain_mm = val
    elif label == "Wind Chill":
        r.wind_chill_c = val
    elif label == "Heat Index":
        r.heat_index_c = val
    elif label == "Sunrise":
        r.sunrise = val
    elif label == "Sunset":
        r.sunset = val


def _assign_hilo_pair(
    r: StationReading, lab_hi: str, val_hi: str, lab_lo: str, val_lo: str
) -> None:
    key = (lab_hi, lab_lo)
    vh, th = _split_value_time(val_hi)
    vl, tl = _split_value_time(val_lo)
    if key == ("High Temperature", "Low Temperature"):
        r.high_temperature, r.high_temperature_time = vh, th
        r.low_temperature, r.low_temperature_time = vl, tl
    elif key == ("High Humidity", "Low Humidity"):
        r.high_humidity, r.high_humidity_time = vh, th
        r.low_humidity, r.low_humidity_time = vl, tl
    elif key == ("High Dew Point", "Low Dew Point"):
        r.high_dew_point, r.high_dew_point_time = vh, th
        r.low_dew_point, r.low_dew_point_time = vl, tl
    elif key == ("High Barometer", "Low Barometer"):
        r.high_barometer, r.high_barometer_time = vh, th
        r.low_barometer, r.low_barometer_time = vl, tl


def _assign_hilo_single(r: StationReading, label: str, val: str) -> None:
    v, t = _split_value_time(val)
    if label == "High Wind Gust":
        r.high_wind_gust, r.high_wind_gust_time = v, t
    elif label == "High Rain Rate":
        r.high_rain_rate, r.high_rain_rate_time = v, t
    elif label == "Low Wind Chill":
        r.low_wind_chill, r.low_wind_chill_time = v, t
    elif label == "High Heat Index":
        r.high_heat_index, r.high_heat_index_time = v, t


def reading_to_row_dict(r: StationReading) -> dict[str, Any]:
    d: dict[str, Any] = {k: v for k, v in r.__dict__.items() if k != "raw_labels"}
    return d


def scrape_station(
    url: str,
    station_id: str | None = None,
    name: str | None = None,
) -> StationReading:
    html = fetch_station_html(url)
    return parse_station_page(html, station_id, url, fallback_name=name)
