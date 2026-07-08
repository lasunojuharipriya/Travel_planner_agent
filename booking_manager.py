"""Mock booking creation/cancellation and disruption-driven re-planning.

In a production deployment, this module would call real flight/hotel booking
APIs and persist state to IBM Cloud Object Storage or Cloudant (IBM Cloud Lite).
"""
import json
from src.granite_client import granite_client

_BOOKINGS = {}  # in-memory demo store: {booking_id: booking_dict}
_next_id = 1


def create_booking(kind: str, details: dict) -> dict:
    global _next_id
    booking_id = f"BK{_next_id:04d}"
    _next_id += 1
    booking = {"id": booking_id, "kind": kind, "status": "confirmed", **details}
    _BOOKINGS[booking_id] = booking
    return booking


def cancel_booking(booking_id: str) -> bool:
    if booking_id in _BOOKINGS:
        _BOOKINGS[booking_id]["status"] = "cancelled"
        return True
    return False


def list_bookings() -> list[dict]:
    return list(_BOOKINGS.values())


def replan_day_for_disruption(itinerary: dict, day_number: int, disruption_reason: str) -> dict:
    """Ask Granite to rewrite a single day's plan given a disruption (weather, delay, etc.)."""
    day = next((d for d in itinerary["days"] if d["day"] == day_number), None)
    if not day:
        return itinerary

    prompt = f"""The following is Day {day_number} of a travel itinerary:
{json.dumps(day, indent=2)}

A disruption has occurred: "{disruption_reason}".

Rewrite ONLY this day's plan to work around the disruption, keeping the same
JSON structure (day, theme, activities, meals, transport, est_cost_inr).
Return ONLY the JSON object for the revised day, no prose."""

    raw = granite_client.generate(prompt, as_json=True)
    try:
        revised_day = json.loads(raw.strip().strip("`"))
        itinerary["days"] = [
            revised_day if d["day"] == day_number else d for d in itinerary["days"]
        ]
        itinerary.setdefault("alerts", []).append(
            f"Day {day_number} updated due to: {disruption_reason}"
        )
    except json.JSONDecodeError:
        itinerary.setdefault("alerts", []).append(
            f"Disruption detected on Day {day_number} ({disruption_reason}), "
            "but automatic re-plan failed — manual review recommended."
        )
    return itinerary
