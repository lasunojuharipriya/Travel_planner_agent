"""Core orchestrator: combines preferences + live context to build an itinerary
via IBM Granite, then fits it to budget.
"""
import json
from src.granite_client import granite_client
from src.weather_service import get_forecast
from src.maps_service import get_points_of_interest
from src.budget_optimizer import rebalance

PLAN_PROMPT_TEMPLATE = """You are an expert travel-planning agent. Build a detailed
day-by-day itinerary as a JSON object with this exact structure:

{{
  "destination": string,
  "days": [
    {{
      "day": int,
      "theme": string,
      "activities": [string, ...],
      "meals": [string, ...],
      "transport": string,
      "est_cost_inr": int
    }}
  ]
}}

Trip details:
- Destination: {destination}
- Duration: {duration_days} days
- Travelers: {travelers}
- Budget (INR): {budget_inr}
- Interests: {interests}
- Pace: {pace}
- Dietary needs: {dietary}
- Weather outlook: {weather_summary}
- Suggested points of interest: {poi_summary}

Return ONLY the itinerary JSON object, no prose, no markdown fences.
"""


def build_itinerary(preferences: dict) -> dict:
    weather = get_forecast(preferences["destination"], preferences["duration_days"])
    pois = get_points_of_interest(preferences["destination"], preferences.get("interests", []))

    prompt = PLAN_PROMPT_TEMPLATE.format(
        destination=preferences["destination"],
        duration_days=preferences["duration_days"],
        travelers=preferences.get("travelers", 1),
        budget_inr=preferences.get("budget_inr", 20000),
        interests=", ".join(preferences.get("interests", [])) or "general sightseeing",
        pace=preferences.get("pace", "moderate"),
        dietary=preferences.get("dietary", "no restrictions"),
        weather_summary=json.dumps(weather),
        poi_summary=json.dumps(pois[:8]),
    )

    raw = granite_client.generate(prompt, as_json=True)
    cleaned = raw.strip().strip("`")
    if cleaned.startswith("json"):
        cleaned = cleaned[4:].strip()

    try:
        itinerary = json.loads(cleaned)
    except json.JSONDecodeError:
        itinerary = {"destination": preferences["destination"], "days": [], "error": "Could not parse Granite output."}

    itinerary["weather_outlook"] = weather
    itinerary = rebalance(itinerary, preferences.get("budget_inr", 20000))
    return itinerary
