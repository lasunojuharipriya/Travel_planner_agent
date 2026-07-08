"""Estimates and rebalances itinerary cost against the user's stated budget."""


def total_cost(itinerary: dict) -> int:
    return sum(day.get("est_cost_inr", 0) for day in itinerary.get("days", []))


def fits_budget(itinerary: dict, budget_inr: int) -> bool:
    return total_cost(itinerary) <= budget_inr


def rebalance(itinerary: dict, budget_inr: int) -> dict:
    """If over budget, trims the most expensive discretionary activities first."""
    current_total = total_cost(itinerary)
    if current_total <= budget_inr:
        itinerary["budget_status"] = "within_budget"
        return itinerary

    overage = current_total - budget_inr
    days_sorted = sorted(itinerary["days"], key=lambda d: d.get("est_cost_inr", 0), reverse=True)

    for day in days_sorted:
        if overage <= 0:
            break
        reducible = int(day.get("est_cost_inr", 0) * 0.2)
        if reducible > 0:
            day["est_cost_inr"] -= reducible
            day.setdefault("notes", []).append("Trimmed optional add-ons to fit budget.")
            overage -= reducible

    itinerary["budget_status"] = "adjusted_to_fit"
    return itinerary
