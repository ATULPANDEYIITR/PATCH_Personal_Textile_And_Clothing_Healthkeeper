"""Application use cases for the personal clothing-care system."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any, Mapping

from .analytics import lifecycle_report
from .care_rules import care_guidance, stain_guidance
from .database import Database
from .models import validate_event_payload, validate_garment_payload
from .recommendations import recommend_repair
from .repository import GarmentRepository

class ClothingCareService:
    """Coordinates domain validation, persistence and application workflows."""

    def __init__(self, database_path: str | Path = "patch.sqlite3"):
        self.database = Database(database_path)
        self.database.initialize()
        self.repository = GarmentRepository(self.database)

    def create_garment(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        return self.repository.create_garment(validate_garment_payload(payload)).to_dict()

    def get_garment(self, garment_id: str) -> dict[str, Any]:
        return self.repository.get_garment(garment_id).to_dict()

    def list_garments(
        self, *, limit: int = 50, offset: int = 0,
        search: str | None = None, include_archived: bool = True,
    ) -> dict[str, Any]:
        if not 1 <= limit <= 200:
            raise ValueError("limit must be between 1 and 200")
        if offset < 0:
            raise ValueError("offset must be zero or greater")
        if search is not None and len(search) > 120:
            raise ValueError("search must be at most 120 characters")
        items = self.repository.list_garments(
            limit=limit, offset=offset, search=search, include_archived=include_archived
        )
        return {
            "items": [item.to_dict() for item in items],
            "limit": limit,
            "offset": offset,
            "total": self.repository.count_garments(
                search=search, include_archived=include_archived
            ),
        }

    def update_garment(self, garment_id: str, changes: Mapping[str, Any]) -> dict[str, Any]:
        normalized = validate_garment_payload(changes, partial=True)
        return self.repository.update_garment(garment_id, normalized).to_dict()

    def delete_garment(self, garment_id: str) -> None:
        self.repository.delete_garment(garment_id)

    def record_event(self, garment_id: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        return self.repository.create_event(garment_id, validate_event_payload(payload)).to_dict()

    def list_events(self, garment_id: str, *, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        if not 1 <= limit <= 500 or offset < 0:
            raise ValueError("event pagination is outside the permitted range")
        return [event.to_dict() for event in self.repository.list_events(
            garment_id, limit=limit, offset=offset
        )]

    def care_due(self, as_of: date | None = None) -> list[dict[str, Any]]:
        return self.repository.list_care_due(as_of=as_of)

    def care_recommendations(self, garment_id: str) -> dict[str, Any]:
        garment = self.get_garment(garment_id)
        return {"garment_id": garment_id, **care_guidance(garment["fabric"])}

    def stain_recommendations(self, stain_type: str) -> dict[str, str]:
        return stain_guidance(stain_type)

    def repair_recommendations(
        self, issue: str, *, condition: str = "good",
        estimated_repair_cost_cents: int | None = None,
        replacement_cost_cents: int | None = None,
    ) -> dict[str, Any]:
        return recommend_repair(
            issue, condition=condition,
            estimated_repair_cost_cents=estimated_repair_cost_cents,
            replacement_cost_cents=replacement_cost_cents,
        )

    def dashboard(self) -> dict[str, Any]:
        return self.repository.analytics_snapshot()

    def lifecycle_report(self, as_of: date | None = None) -> dict[str, Any]:
        garments, events = self.repository.lifecycle_rows()
        return lifecycle_report(garments, events, as_of=as_of)

    def audit_events(self, *, limit: int = 100) -> list[dict[str, Any]]:
        if not 1 <= limit <= 500:
            raise ValueError("audit limit must be between 1 and 500")
        return self.repository.list_audit_events(limit=limit)

    def export_csv(self) -> str:
        from .exports import export_csv
        return export_csv(self)

    def export_json(self) -> str:
        from .exports import export_json
        return export_json(self)

    def health(self) -> dict[str, str]:
        return {"status": "ok", "database": self.database.integrity_check()}

    # Compatibility methods for the original scaffold's ProjectService.
    def create(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        return self.create_garment(payload)

    def get(self, record_id: str) -> dict[str, Any]:
        return self.get_garment(record_id)

    def list(self) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []
        offset = 0
        while True:
            page = self.list_garments(limit=200, offset=offset)
            records.extend(page["items"])
            offset += len(page["items"])
            if not page["items"] or offset >= page["total"]:
                return records

ProjectService = ClothingCareService
