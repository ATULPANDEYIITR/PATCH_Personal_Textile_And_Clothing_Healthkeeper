"""SQLite connection management and versioned schema migrations."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

SCHEMA_VERSION = 1

_MIGRATION_1 = """
CREATE TABLE IF NOT EXISTS garments (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL CHECK(length(name) BETWEEN 1 AND 120),
    category TEXT NOT NULL,
    fabric TEXT NOT NULL,
    condition TEXT NOT NULL,
    status TEXT NOT NULL,
    brand TEXT,
    color TEXT,
    size TEXT,
    purchase_date TEXT,
    purchase_price_cents INTEGER CHECK(purchase_price_cents IS NULL OR purchase_price_cents >= 0),
    care_interval_days INTEGER NOT NULL DEFAULT 30 CHECK(care_interval_days BETWEEN 1 AND 3650),
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_garments_status ON garments(status);
CREATE INDEX IF NOT EXISTS idx_garments_category ON garments(category);
CREATE INDEX IF NOT EXISTS idx_garments_fabric ON garments(fabric COLLATE NOCASE);

CREATE TABLE IF NOT EXISTS care_events (
    id TEXT PRIMARY KEY,
    garment_id TEXT NOT NULL REFERENCES garments(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL CHECK(event_type IN ('wash', 'stain', 'repair', 'wear', 'inspection')),
    event_date TEXT NOT NULL,
    description TEXT NOT NULL,
    cost_cents INTEGER NOT NULL DEFAULT 0 CHECK(cost_cents >= 0),
    outcome TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_events_garment_date ON care_events(garment_id, event_date DESC);
CREATE INDEX IF NOT EXISTS idx_events_type_date ON care_events(event_type, event_date DESC);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    payload_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_entity ON audit_log(entity_type, entity_id, id DESC);
CREATE INDEX IF NOT EXISTS idx_audit_occurred ON audit_log(occurred_at DESC);
"""

class Database:
    """Owns database initialization and short-lived SQLite connections."""

    def __init__(self, path: str | Path):
        raw_path = str(path)
        self.path = raw_path if raw_path == ":memory:" else str(Path(raw_path).expanduser())
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection

    def initialize(self) -> None:
        connection = self.connect()
        try:
            if self.path != ":memory:":
                connection.execute("PRAGMA journal_mode = WAL")
            version = int(connection.execute("PRAGMA user_version").fetchone()[0])
            if version > SCHEMA_VERSION:
                raise RuntimeError(
                    f"database schema version {version} is newer than supported version {SCHEMA_VERSION}"
                )
            if version < 1:
                try:
                    connection.executescript(
                        "BEGIN IMMEDIATE;\n" + _MIGRATION_1
                        + f"\nPRAGMA user_version = {SCHEMA_VERSION};\nCOMMIT;"
                    )
                except sqlite3.Error:
                    connection.rollback()
                    raise
        finally:
            connection.close()
        if self.path != ":memory:" and os.name == "posix":
            Path(self.path).chmod(0o600)

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        connection = self.connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def integrity_check(self) -> str:
        connection = self.connect()
        try:
            return str(connection.execute("PRAGMA integrity_check").fetchone()[0])
        finally:
            connection.close()
