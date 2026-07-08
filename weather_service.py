"""Fetches weather context for a destination/date range.

Uses OpenWeather if OPENWEATHER_API_KEY is set; otherwise returns seeded demo data
so the rest of the pipeline can still run.
"""
import requests
from config import config


def get_forecast(destination: str, days: int = 5) -> list[dict]:
    if config.OPENWEATHER_API_KEY:
        try:
            geo = requests.get(
                "https://api.openweathermap.org/geo/1.0/direct",
                params={"q": destination, "limit": 1, "appid": config.OPENWEATHER_API_KEY},
                timeout=10,
            ).json()
            if geo:
                lat, lon = geo[0]["lat"], geo[0]["lon"]
                data = requests.get(
                    "https://api.openweathermap.org/data/2.5/forecast",
                    params={"lat": lat, "lon": lon, "appid": config.OPENWEATHER_API_KEY, "units": "metric"},
                    timeout=10,
                ).json()
                return _summarize_forecast(data, days)
        except requests.RequestException:
            pass  # fall through to demo data

    return _demo_forecast(days)


def _summarize_forecast(raw: dict, days: int) -> list[dict]:
    daily = {}
    for entry in raw.get("list", []):
        date = entry["dt_txt"].split(" ")[0]
        daily.setdefault(date, []).append(entry)

    summary = []
    for date, entries in list(daily.items())[:days]:
        temps = [e["main"]["temp"] for e in entries]
        conditions = [e["weather"][0]["main"] for e in entries]
        summary.append({
            "date": date,
            "avg_temp_c": round(sum(temps) / len(temps), 1),
            "condition": max(set(conditions), key=conditions.count),
        })
    return summary


def _demo_forecast(days: int) -> list[dict]:
    conditions_cycle = ["Sunny", "Partly Cloudy", "Rain", "Sunny", "Clear"]
    return [
        {"date": f"Day {i + 1}", "avg_temp_c": 29 - i, "condition": conditions_cycle[i % len(conditions_cycle)]}
        for i in range(days)
    ]
