"""Persistence operations for garments, care events and audit records."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

from .database import Database
from .models import CareEvent, Garment, NotFoundError, new_id, utc_now

_GARMENT_COLUMNS = {
    "name", "category", "fabric", "condition", "status", "brand", "color",
    "size", "purchase_date", "purchase_price_cents", "care_interval_days", "notes",
}

class GarmentRepository:
    """SQLite repository; each write and its audit event share one transaction."""

    def __init__(self, database: Database):
        self.database = database

    @staticmethod
    def _audit(connection, entity_type: str, entity_id: str, action: str, payload: dict[str, Any]) -> None:
        connection.execute(
            "INSERT INTO audit_log(entity_type, entity_id, action, occurred_at, payload_json) "
            "VALUES (?, ?, ?, ?, ?)",
            (entity_type, entity_id, action, utc_now(), json.dumps(payload, sort_keys=True, ensure_ascii=False)),
        )

    @staticmethod
    def _garment(connection, garment_id: str) -> Garment:
        row = connection.execute("SELECT * FROM garments WHERE id = ?", (garment_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"garment not found: {garment_id}")
        return Garment.from_row(row)

    def create_garment(self, payload: dict[str, Any]) -> Garment:
        garment_id = new_id()
        now = utc_now()
        values = {"id": garment_id, **payload, "created_at": now, "updated_at": now}
        columns = list(values)
        with self.database.transaction() as connection:
            connection.execute(
                f"INSERT INTO garments ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})",
                tuple(values[column] for column in columns),
            )
            self._audit(connection, "garment", garment_id, "created", payload)
            return self._garment(connection, garment_id)

    def get_garment(self, garment_id: str) -> Garment:
        connection = self.database.connect()
        try:
            return self._garment(connection, garment_id)
        finally:
            connection.close()

    def list_garments(
        self, *, limit: int = 50, offset: int = 0, search: str | None = None,
        include_archived: bool = True,
    ) -> list[Garment]:
        clauses: list[str] = []
        parameters: list[Any] = []
        if not include_archived:
            clauses.append("status = 'active'")
        if search:
            pattern = f"%{search.strip()}%"
            clauses.append("(name LIKE ? OR category LIKE ? OR fabric LIKE ? OR brand LIKE ? OR color LIKE ?)")
            parameters.extend([pattern] * 5)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        connection = self.database.connect()
        try:
            rows = connection.execute(
                f"SELECT * FROM garments {where} ORDER BY updated_at DESC, name COLLATE NOCASE LIMIT ? OFFSET ?",
                (*parameters, limit, offset),
            ).fetchall()
            return [Garment.from_row(row) for row in rows]
        finally:
            connection.close()

    def count_garments(self, *, search: str | None = None, include_archived: bool = True) -> int:
        clauses: list[str] = []
        parameters: list[Any] = []
        if not include_archived:
            clauses.append("status = 'active'")
        if search:
            pattern = f"%{search.strip()}%"
            clauses.append("(name LIKE ? OR category LIKE ? OR fabric LIKE ? OR brand LIKE ? OR color LIKE ?)")
            parameters.extend([pattern] * 5)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        connection = self.database.connect()
        try:
            return int(connection.execute(
                f"SELECT COUNT(*) FROM garments {where}", parameters
            ).fetchone()[0])
        finally:
            connection.close()

    def update_garment(self, garment_id: str, changes: dict[str, Any]) -> Garment:
        now = utc_now()
        columns = [column for column in changes if column in _GARMENT_COLUMNS]
        if len(columns) != len(changes):
            raise ValueError("unsupported garment field")
        with self.database.transaction() as connection:
            self._garment(connection, garment_id)
            assignments = [f"{column} = ?" for column in columns]
            assignments.append("updated_at = ?")
            values = [changes[column] for column in columns] + [now, garment_id]
            connection.execute(f"UPDATE garments SET {', '.join(assignments)} WHERE id = ?", values)
            self._audit(connection, "garment", garment_id, "updated", changes)
            return self._garment(connection, garment_id)

    def delete_garment(self, garment_id: str) -> None:
        with self.database.transaction() as connection:
            self._garment(connection, garment_id)
            self._audit(connection, "garment", garment_id, "deleted", {})
            connection.execute("DELETE FROM garments WHERE id = ?", (garment_id,))

    def create_event(self, garment_id: str, payload: dict[str, Any]) -> CareEvent:
        event_id = new_id()
        now = utc_now()
        with self.database.transaction() as connection:
            self._garment(connection, garment_id)
            connection.execute(
                "INSERT INTO care_events(id, garment_id, event_type, event_date, description, "
                "cost_cents, outcome, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (event_id, garment_id, payload["event_type"], payload["event_date"],
                 payload["description"], payload["cost_cents"], payload["outcome"], now),
            )
            self._audit(connection, "care_event", event_id, "created", {"garment_id": garment_id, **payload})
            row = connection.execute("SELECT * FROM care_events WHERE id = ?", (event_id,)).fetchone()
            return CareEvent.from_row(row)

    def list_events(self, garment_id: str, *, limit: int = 100, offset: int = 0) -> list[CareEvent]:
        connection = self.database.connect()
        try:
            self._garment(connection, garment_id)
            rows = connection.execute(
                "SELECT * FROM care_events WHERE garment_id = ? "
                "ORDER BY event_date DESC, created_at DESC LIMIT ? OFFSET ?",
                (garment_id, limit, offset),
            ).fetchall()
            return [CareEvent.from_row(row) for row in rows]
        finally:
            connection.close()

    def list_care_due(self, as_of: date | None = None) -> list[dict[str, Any]]:
        reference_date = (as_of or date.today()).isoformat()
        connection = self.database.connect()
        try:
            rows = connection.execute(
                """
                SELECT * FROM (
                    SELECT g.*,
                        COALESCE(
                            (SELECT MAX(e.event_date) FROM care_events e
                             WHERE e.garment_id = g.id AND e.event_type = 'wash'),
                            g.purchase_date, substr(g.created_at, 1, 10)
                        ) AS last_care_date,
                        date(
                            COALESCE(
                                (SELECT MAX(e.event_date) FROM care_events e
                                 WHERE e.garment_id = g.id AND e.event_type = 'wash'),
                                g.purchase_date, substr(g.created_at, 1, 10)
                            ), '+' || g.care_interval_days || ' days'
                        ) AS due_date
                    FROM garments g WHERE g.status = 'active'
                )
                WHERE due_date <= ? ORDER BY due_date ASC, name COLLATE NOCASE
                """, (reference_date,)
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            connection.close()

    def list_audit_events(self, *, limit: int = 100) -> list[dict[str, Any]]:
        connection = self.database.connect()
        try:
            rows = connection.execute(
                "SELECT id, entity_type, entity_id, action, occurred_at, payload_json "
                "FROM audit_log ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [{**dict(row), "payload": json.loads(row["payload_json"])} for row in rows]
        finally:
            connection.close()

    def analytics_snapshot(self) -> dict[str, Any]:
        connection = self.database.connect()
        try:
            total = connection.execute(
                "SELECT COUNT(*) AS total, "
                "SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) AS active, "
                "SUM(CASE WHEN status = 'archived' THEN 1 ELSE 0 END) AS archived, "
                "SUM(CASE WHEN condition = 'poor' THEN 1 ELSE 0 END) AS poor_condition, "
                "COALESCE(SUM(purchase_price_cents), 0) AS purchase_spend FROM garments"
            ).fetchone()
            repair = connection.execute(
                "SELECT COALESCE(SUM(cost_cents), 0) FROM care_events WHERE event_type = 'repair'"
            ).fetchone()[0]
            event_count = connection.execute("SELECT COUNT(*) FROM care_events").fetchone()[0]
            return {
                "garments_total": int(total["total"] or 0),
                "garments_active": int(total["active"] or 0),
                "garments_archived": int(total["archived"] or 0),
                "garments_poor_condition": int(total["poor_condition"] or 0),
                "purchase_spend_cents": int(total["purchase_spend"] or 0),
                "repair_spend_cents": int(repair or 0),
                "care_events_total": int(event_count or 0),
            }
        finally:
            connection.close()

    def lifecycle_rows(self) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        connection = self.database.connect()
        try:
            garments = [dict(row) for row in connection.execute("SELECT * FROM garments").fetchall()]
            events = [dict(row) for row in connection.execute(
                "SELECT event_type, cost_cents FROM care_events"
            ).fetchall()]
            return garments, events
        finally:
            connection.close()
