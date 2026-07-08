"""
Basic tests for the Travel Planner Agent (run in DEMO_MODE, no live IBM
credentials required).

Run with:  pytest tests/
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.itinerary_planner import build_itinerary
from src.preference_parser import parse_preferences
from src.budget_optimizer import total_cost, fits_budget, rebalance


def test_parse_preferences_returns_expected_keys():
    prefs = parse_preferences("4 day relaxed beach trip to Goa, budget 25000, love seafood")
    for key in ["destination", "duration_days", "budget_inr", "travelers", "interests", "pace", "dietary"]:
        assert key in prefs


def test_build_itinerary_returns_days():
    prefs = {
        "destination": "Goa, India",
        "duration_days": 2,
        "budget_inr": 15000,
        "travelers": 2,
        "interests": ["beaches", "seafood"],
        "pace": "relaxed",
        "dietary": "no restrictions",
    }
    itinerary = build_itinerary(prefs)
    assert "days" in itinerary
    assert isinstance(itinerary["days"], list)
    assert "budget_status" in itinerary


def test_budget_rebalance_flags_status():
    itinerary = {
        "days": [
            {"day": 1, "est_cost_inr": 10000},
            {"day": 2, "est_cost_inr": 10000},
        ]
    }
    assert total_cost(itinerary) == 20000
    assert not fits_budget(itinerary, 15000)

    rebalanced = rebalance(itinerary, 15000)
    assert rebalanced["budget_status"] == "adjusted_to_fit"
