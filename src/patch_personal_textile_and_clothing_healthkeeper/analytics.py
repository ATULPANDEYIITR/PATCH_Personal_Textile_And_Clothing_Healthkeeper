"""Lifecycle analytics derived from stored garment and care-event records."""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime
from typing import Any, Iterable

def lifecycle_report(
    garments: Iterable[dict[str, Any]],
    events: Iterable[dict[str, Any]],
    *,
    as_of: date | None = None,
) -> dict[str, Any]:
    """Calculate transparent household-level age, condition and maintenance metrics."""
    reference = as_of or date.today()
    garment_rows = list(garments)
    event_rows = list(events)
    ages: list[int] = []
    oldest: dict[str, Any] | None = None
    conditions: Counter[str] = Counter()
    fabrics: Counter[str] = Counter()
    for garment in garment_rows:
        conditions[str(garment.get("condition", "unknown"))] += 1
        fabrics[str(garment.get("fabric", "unknown")).casefold()] += 1
        raw_date = garment.get("purchase_date") or str(garment.get("created_at", ""))[:10]
        try:
            acquired = date.fromisoformat(raw_date)
        except (TypeError, ValueError):
            continue
        age = max(0, (reference - acquired).days)
        ages.append(age)
        if oldest is None or age > oldest["age_days"]:
            oldest = {"garment_id": garment.get("id"), "name": garment.get("name"), "age_days": age}
    event_counts: Counter[str] = Counter(str(event.get("event_type", "unknown")) for event in event_rows)
    repair_spend = sum(
        int(event.get("cost_cents") or 0)
        for event in event_rows if event.get("event_type") == "repair"
    )
    purchase_spend = sum(int(g.get("purchase_price_cents") or 0) for g in garment_rows)
    average_age = round(sum(ages) / len(ages), 1) if ages else None
    return {
        "garments_analysed": len(garment_rows),
        "average_age_days": average_age,
        "oldest_garment": oldest,
        "condition_distribution": dict(sorted(conditions.items())),
        "fabric_distribution": dict(sorted(fabrics.items())),
        "care_event_distribution": dict(sorted(event_counts.items())),
        "purchase_spend_cents": purchase_spend,
        "repair_spend_cents": repair_spend,
        "events_analysed": len(event_rows),
    }
