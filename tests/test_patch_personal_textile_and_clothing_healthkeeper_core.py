"""Automated tests for PATCH_Personal_Textile_And_Clothing_Healthkeeper."""
from patch_personal_textile_and_clothing_healthkeeper.service import ProjectService

def test_service_creates_and_retrieves_records():
    service = ProjectService()
    record = service.create({"name": "sample"})
    assert service.get(record["id"])["name"] == "sample"

def test_service_rejects_empty_payload():
    service = ProjectService()
    try:
        service.create({})
    except ValueError:
        pass
    else:
        raise AssertionError("Empty payload must be rejected")
