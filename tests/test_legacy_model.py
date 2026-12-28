"""Regression tests for the scaffold-era ProjectRecord model."""

from patch_personal_textile_and_clothing_healthkeeper.models import ProjectRecord

def test_project_record_keeps_timestamped_generic_payload():
    record = ProjectRecord({"legacy_field": "supported"})
    assert record.data["legacy_field"] == "supported"
    assert len(record.id) == 36
    assert record.created_at.endswith("+00:00")

def test_project_record_rejects_empty_payload():
    try:
        ProjectRecord({})
    except ValueError:
        pass
    else:
        raise AssertionError("An empty legacy payload must be rejected")
