"""SQLite persistence, transactions and audit tests."""

import pytest

from patch_personal_textile_and_clothing_healthkeeper.models import NotFoundError
from patch_personal_textile_and_clothing_healthkeeper.service import ClothingCareService

def make_service(tmp_path):
    return ClothingCareService(tmp_path / "patch.sqlite3")

def test_garment_persists_across_service_instances(tmp_path):
    first = make_service(tmp_path)
    created = first.create_garment({"name": "Wool coat", "fabric": "wool"})
    second = make_service(tmp_path)
    assert second.get_garment(created["id"])["name"] == "Wool coat"

def test_search_pagination_and_archive_filter(tmp_path):
    service = make_service(tmp_path)
    service.create_garment({"name": "Blue shirt", "fabric": "cotton"})
    service.create_garment({"name": "Black trousers", "fabric": "wool"})
    page = service.list_garments(limit=1, search="shirt")
    assert page["total"] == 1
    assert page["items"][0]["name"] == "Blue shirt"
    service.update_garment(page["items"][0]["id"], {"status": "archived"})
    assert service.list_garments(include_archived=False)["items"][0]["name"] == "Black trousers"

def test_event_and_audit_are_written(tmp_path):
    service = make_service(tmp_path)
    garment = service.create_garment({"name": "Cotton tee", "fabric": "cotton"})
    service.record_event(garment["id"], {
        "event_type": "repair", "description": "Reinforced seam", "cost_cents": 450
    })
    assert service.list_events(garment["id"])[0]["cost_cents"] == 450
    assert len(service.audit_events()) == 2

def test_missing_garment_raises_typed_error(tmp_path):
    service = make_service(tmp_path)
    with pytest.raises(NotFoundError):
        service.get_garment("missing")

def test_deleting_garment_cascades_events_but_keeps_audit(tmp_path):
    service = make_service(tmp_path)
    garment = service.create_garment({"name": "Scarf", "fabric": "silk"})
    service.record_event(garment["id"], {"event_type": "wash", "description": "Hand washed"})
    service.delete_garment(garment["id"])
    assert len(service.audit_events()) == 3
    with pytest.raises(NotFoundError):
        service.get_garment(garment["id"])
