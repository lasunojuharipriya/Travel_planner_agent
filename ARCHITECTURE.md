# Architecture — Travel Planner Agent

## High-Level Flow

```
                 ┌─────────────────────────┐
                 │        User (UI)        │
                 │   Streamlit chat/app    │
                 └────────────┬────────────┘
                              │ free-text request
                              ▼
                 ┌─────────────────────────┐
                 │  preference_parser.py    │
                 │  (Granite: NL -> JSON)   │
                 └────────────┬────────────┘
                              │ structured preferences
                              ▼
        ┌───────────────────────────────────────────┐
        │              itinerary_planner.py          │
        │   Orchestrates the plan using Granite +    │
        │   live context (weather, maps, budget)     │
        └───┬───────────┬───────────┬────────────┬───┘
            │           │           │            │
            ▼           ▼           ▼            ▼
   weather_service  maps_service  budget_optimizer  booking_manager
   (real-time wx)   (routes/POI)  (cost fitting)   (mock bookings +
                                                     change alerts)
                              │
                              ▼
                 ┌─────────────────────────┐
                 │     granite_client.py    │
                 │  IBM watsonx.ai Runtime  │
                 │   (Granite foundation    │
                 │        model)            │
                 └────────────┬────────────┘
                              │
                              ▼
                 ┌─────────────────────────┐
                 │   IBM Cloud Lite acct.   │
                 │  (IAM, watsonx.ai, COS)  │
                 └─────────────────────────┘
```

## Components

- **app.py** — Streamlit front end. Collects trip requirements conversationally,
  displays the generated itinerary, and lets the user "simulate" a disruption
  (e.g., rain alert) to see the agent re-plan.

- **preference_parser.py** — Sends the user's free-text request to Granite with a
  strict JSON-output instruction, returning structured fields: destination(s),
  dates/duration, budget, traveler count, interests, pace, dietary needs.

- **itinerary_planner.py** — The core orchestrator. Combines structured preferences
  with live weather + maps context, then prompts Granite to draft a day-by-day
  itinerary (POIs, transport legs, meal suggestions, local tips).

- **weather_service.py** — Fetches forecast data for the destination/date range
  (pluggable: OpenWeather API; falls back to seeded demo data).

- **maps_service.py** — Resolves points of interest, distances, and travel time
  between stops (pluggable: Google Maps / OpenRouteService; falls back to seeded
  demo data).

- **budget_optimizer.py** — Estimates per-day cost (stay + transport + food +
  activities) and rebalances the itinerary if it exceeds the stated budget.

- **booking_manager.py** — Mock booking creation/cancellation and a simple
  "disruption" event (flight delay, weather alert) that triggers Granite-powered
  re-planning of the affected day(s).

- **granite_client.py** — Thin wrapper around the **watsonx.ai `/ml/v1/text/generation`**
  (or Chat) endpoint, handling IAM token exchange, retries, and prompt templating
  for the IBM **Granite** model family.

## Why IBM Granite / watsonx.ai

- Enterprise-grade, governed foundation model available on a **Lite (free) plan**,
  satisfying the mandatory tech requirement without needing a paid subscription.
- Strong instruction-following for structured JSON extraction (preferences parsing)
  and long-form structured generation (itineraries).
- Runs entirely within **IBM Cloud**, keeping model access, IAM, and (optionally)
  storage inside one ecosystem — simplifying the "IBM Cloud Lite services" mandate.

## Data Flow for Re-Planning (Disruption Handling)

1. `booking_manager.py` detects/simulates a disruption (e.g., heavy rain on Day 2).
2. The affected day's itinerary + reason is sent back into `itinerary_planner.py`.
3. Granite is prompted with the original plan, the disruption, and constraints,
   and returns only the revised day, preserving the rest of the trip.
4. `app.py` displays a diff: "Day 2 updated due to weather alert."
