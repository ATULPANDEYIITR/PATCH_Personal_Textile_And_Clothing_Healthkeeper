"""Application-service behavior tests."""

import pytest

from patch_personal_textile_and_clothing_healthkeeper.service import ClothingCareService

def test_service_rejects_unbounded_pagination(tmp_path):
    service = ClothingCareService(tmp_path / "patch.sqlite3")
    with pytest.raises(ValueError):
        service.list_garments(limit=5000)
    with pytest.raises(ValueError):
        service.audit_events(limit=0)

def test_health_checks_sqlite_integrity(tmp_path):
    service = ClothingCareService(tmp_path / "patch.sqlite3")
    assert service.health() == {"status": "ok", "database": "ok"}
