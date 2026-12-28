"""Database migration, file handling and integrity tests."""

import sqlite3

import pytest

from patch_personal_textile_and_clothing_healthkeeper.database import Database, SCHEMA_VERSION

def test_database_initializes_schema_and_creates_parent(tmp_path):
    path = tmp_path / "nested" / "state.sqlite3"
    database = Database(path)
    database.initialize()
    connection = sqlite3.connect(path)
    try:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION
        names = {
            row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        assert {"garments", "care_events", "audit_log"} <= names
    finally:
        connection.close()
    assert database.integrity_check() == "ok"

def test_database_rejects_a_newer_schema_version(tmp_path):
    path = tmp_path / "future.sqlite3"
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA user_version = 999")
    connection.close()
    with pytest.raises(RuntimeError):
        Database(path).initialize()

def test_database_expands_home_directory_marker(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    database = Database("~/patch/state.sqlite3")
    database.initialize()
    assert database.path == str(tmp_path / "patch" / "state.sqlite3")
