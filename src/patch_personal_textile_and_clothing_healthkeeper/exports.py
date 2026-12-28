"""Portable CSV and JSON exports for household-owned clothing records."""

from __future__ import annotations

import csv
import io
import json
from typing import Any

GARMENT_EXPORT_FIELDS = [
    "id", "name", "category", "fabric", "condition", "status", "brand", "color",
    "size", "purchase_date", "purchase_price_cents", "care_interval_days",
    "notes", "created_at", "updated_at",
]

def _all_garments(service) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    offset = 0
    while True:
        page = service.list_garments(limit=200, offset=offset)
        records.extend(page["items"])
        offset += len(page["items"])
        if not page["items"] or offset >= page["total"]:
            return records

def _all_events(service, garment_id: str) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    offset = 0
    while True:
        page = service.list_events(garment_id, limit=500, offset=offset)
        records.extend(page)
        offset += len(page)
        if len(page) < 500:
            return records

def export_csv(service) -> str:
    """Export the complete garment inventory as CSV text."""
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=GARMENT_EXPORT_FIELDS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(_all_garments(service))
    return output.getvalue()

def export_json(service) -> str:
    """Export garments and their complete care histories as JSON."""
    records: list[dict[str, Any]] = []
    for garment in _all_garments(service):
        records.append({
            "garment": garment,
            "care_events": _all_events(service, garment["id"]),
        })
    return json.dumps({"format_version": 1, "garments": records}, indent=2, ensure_ascii=False)
