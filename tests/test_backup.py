"""Backup creation and validation tests."""

import sqlite3

import pytest

from patch_personal_textile_and_clothing_healthkeeper.backup import create_backup
from patch_personal_textile_and_clothing_healthkeeper.service import ClothingCareService

def test_backup_is_consistent_and_can_be_opened(tmp_path):
    database = tmp_path / "primary.sqlite3"
    ClothingCareService(database).create_garment({"name": "Raincoat", "fabric": "polyester"})
    backup = tmp_path / "backups" / "snapshot.sqlite3"
    result = create_backup(database, backup)
    assert result["integrity"] == "ok"
    connection = sqlite3.connect(backup)
    try:
        assert connection.execute("SELECT COUNT(*) FROM garments").fetchone()[0] == 1
        assert connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    finally:
        connection.close()

def test_backup_rejects_same_source_and_destination(tmp_path):
    database = tmp_path / "primary.sqlite3"
    ClothingCareService(database)
    with pytest.raises(ValueError):
        create_backup(database, database)
