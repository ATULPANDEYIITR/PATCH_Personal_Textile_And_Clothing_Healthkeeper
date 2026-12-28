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

def export_csv(service) -> str:
    """Export a complete garment inventory as CSV text."""
    inventory = service.list_garments(limit=200, offset=0)["items"]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=GARMENT_EXPORT_FIELDS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(inventory)
    return output.getvalue()

def export_json(service) -> str:
    """Export garments and their care history in a portable JSON document."""
    inventory = service.list_garments(limit=200, offset=0)["items"]
    records: list[dict[str, Any]] = []
    for garment in inventory:
        records.append({
            "garment": garment,
            "care_events": service.list_events(garment["id"], limit=500),
        })
    return json.dumps({"format_version": 1, "garments": records}, indent=2, ensure_ascii=False)
