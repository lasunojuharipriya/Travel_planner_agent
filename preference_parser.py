"""Converts a user's free-text travel request into structured preferences using Granite."""
import json
from src.granite_client import granite_client

PROMPT_TEMPLATE = """You are a travel-planning assistant. Extract the user's trip
preferences from the message below and Return ONLY valid JSON (no prose, no
markdown fences) with these preferences keys:

destination (string), duration_days (int), budget_inr (int), travelers (int),
interests (list of strings), pace ("relaxed"|"moderate"|"packed"), dietary (string)

If a field isn't mentioned, make a sensible assumption.

User message: \"\"\"{user_message}\"\"\"
"""


def parse_preferences(user_message: str) -> dict:
    prompt = PROMPT_TEMPLATE.format(user_message=user_message)
    raw = granite_client.generate(prompt, as_json=True)
    cleaned = raw.strip().strip("`")
    if cleaned.startswith("json"):
        cleaned = cleaned[4:].strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback defaults if Granite's output couldn't be parsed
        return {
            "destination": "Unknown",
            "duration_days": 3,
            "budget_inr": 20000,
            "travelers": 1,
            "interests": [],
            "pace": "moderate",
            "dietary": "no restrictions",
        }
