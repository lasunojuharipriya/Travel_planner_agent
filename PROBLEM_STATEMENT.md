# Problem Statement No. 5 — Travel Planner Agent

## The Challenge

A Travel Planner Agent is an AI-powered assistant that helps users plan trips
efficiently and intelligently.

It uses real-time data to suggest destinations, build itineraries, and recommend
transport and accommodation options.

By understanding user preferences, budgets, and constraints, it tailors personalized
travel plans.

Integrated with maps, weather updates, and local guides, it ensures a smooth travel
experience.

The agent can also manage bookings, alert users to changes, and optimize schedules
on the go.

This smart assistant transforms complex travel planning into a seamless, enjoyable
process.

## Mandatory Technology

Use of **IBM Cloud Lite services / IBM Granite** is mandatory.

This solution uses:
- **IBM Granite** foundation model (served via **watsonx.ai**) as the reasoning
  engine behind preference understanding, itinerary drafting, and dynamic re-planning.
- **IBM Cloud Lite** account services (watsonx.ai Runtime, IAM, and optionally Cloud
  Object Storage) to host and authenticate the model calls.

## Expected Deliverables (mapped to this repo)

| Deliverable                          | Location                                   |
|----------------------------------------|---------------------------------------------|
| Working prototype                     | `app.py` + `src/`                           |
| Architecture & design                 | `docs/ARCHITECTURE.md`, `docs/architecture_diagram.svg` |
| IBM Granite / watsonx integration     | `src/granite_client.py`                     |
| Sample data / demo mode               | `data/sample_destinations.json`             |
| Tests                                 | `tests/test_itinerary_planner.py`           |
| Setup instructions                    | `README.md`                                 |
