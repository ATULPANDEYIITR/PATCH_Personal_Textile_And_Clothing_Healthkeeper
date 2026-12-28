"""Regression tests for the original package entry points."""

from patch_personal_textile_and_clothing_healthkeeper.service import ProjectService

def test_service_alias_creates_and_retrieves_a_garment(tmp_path):
    service = ProjectService(tmp_path / "records.sqlite3")
    record = service.create_garment({"name": "Oxford shirt", "fabric": "cotton"})
    assert service.get_garment(record["id"])["name"] == "Oxford shirt"

def test_service_rejects_empty_garment_payload(tmp_path):
    service = ProjectService(tmp_path / "records.sqlite3")
    try:
        service.create_garment({})
    except ValueError:
        pass
    else:
        raise AssertionError("An empty garment payload must be rejected")
