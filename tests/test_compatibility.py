"""Compatibility regression tests for the scaffold-era public API."""

from patch_personal_textile_and_clothing_healthkeeper.api import create_record, get_record
from patch_personal_textile_and_clothing_healthkeeper.service import ProjectService

def test_project_service_retains_create_get_and_list_methods(tmp_path):
    service = ProjectService(tmp_path / "legacy.sqlite3")
    created = service.create({"name": "Everyday shirt"})
    assert service.get(created["id"])["name"] == "Everyday shirt"
    assert [item["id"] for item in service.list()] == [created["id"]]

def test_original_api_facade_functions_remain_importable(tmp_path, monkeypatch):
    from patch_personal_textile_and_clothing_healthkeeper import api

    monkeypatch.setattr(api, "_default_service", ProjectService(tmp_path / "api-legacy.sqlite3"))
    created = create_record({"name": "Legacy garment"})
    assert get_record(created["id"])["name"] == "Legacy garment"
