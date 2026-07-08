"""Resolves points of interest and travel legs between stops.

Uses a real maps/places provider if MAPS_API_KEY is set; otherwise returns
seeded demo data (see data/sample_destinations.json).
"""
import json
import os
from config import config

_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sample_destinations.json")


def get_points_of_interest(destination: str, interests: list[str]) -> list[dict]:
    if config.MAPS_API_KEY:
        # Placeholder for a real Google Maps / OpenRouteService integration.
        # Example:
        # resp = requests.get("https://maps.googleapis.com/maps/api/place/textsearch/json",
        #                     params={"query": f"{interests} in {destination}", "key": config.MAPS_API_KEY})
        pass

    return _demo_pois(destination, interests)


def _demo_pois(destination: str, interests: list[str]) -> list[dict]:
    with open(_DATA_PATH, "r") as f:
        catalog = json.load(f)

    entry = catalog.get(destination) or next(iter(catalog.values()))
    pois = entry["points_of_interest"]

    if interests:
        matched = [p for p in pois if any(tag in p.get("tags", []) for tag in interests)]
        return matched or pois
    return pois


def estimate_travel_time(origin: str, destination: str) -> str:
    """Placeholder distance/time estimator (demo mode only)."""
    return "~25 minutes by taxi (demo estimate)"
