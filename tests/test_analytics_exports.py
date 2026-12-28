"""Lifecycle and export tests."""

import csv
import io
import json
from datetime import date

from patch_personal_textile_and_clothing_healthkeeper.analytics import lifecycle_report
from patch_personal_textile_and_clothing_healthkeeper.service import ClothingCareService

def test_lifecycle_metrics_are_derived_from_real_records():
    report = lifecycle_report(
        [{"id": "1", "name": "Coat", "purchase_date": "2020-01-01",
          "condition": "good", "fabric": "wool", "purchase_price_cents": 10000}],
        [{"event_type": "repair", "cost_cents": 1200}],
        as_of=date(2020, 1, 11),
    )
    assert report["average_age_days"] == 10
    assert report["repair_spend_cents"] == 1200
    assert report["oldest_garment"]["name"] == "Coat"

def test_due_care_uses_purchase_date_and_wash_events(tmp_path):
    service = ClothingCareService(tmp_path / "patch.sqlite3")
    garment = service.create_garment({
        "name": "Jacket", "fabric": "denim", "purchase_date": "2024-01-01",
        "care_interval_days": 30,
    })
    due = service.care_due(as_of=date(2024, 2, 1))
    assert any(item["id"] == garment["id"] for item in due)
    service.record_event(garment["id"], {
        "event_type": "wash", "event_date": "2024-01-31", "description": "Cool wash"
    })
    due_after_wash = service.care_due(as_of=date(2024, 2, 1))
    assert all(item["id"] != garment["id"] for item in due_after_wash)

def test_csv_and_json_exports_contain_saved_records(tmp_path):
    service = ClothingCareService(tmp_path / "patch.sqlite3")
    garment = service.create_garment({"name": "Silk scarf", "fabric": "silk"})
    csv_rows = list(csv.DictReader(io.StringIO(service.export_csv())))
    json_data = json.loads(service.export_json())
    assert csv_rows[0]["name"] == "Silk scarf"
    assert json_data["garments"][0]["garment"]["id"] == garment["id"]
