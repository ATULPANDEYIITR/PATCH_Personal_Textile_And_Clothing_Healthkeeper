"""Validated domain objects and input normalization for PATCH."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Mapping
from uuid import uuid4

GARMENT_CATEGORIES = {"top", "bottom", "outerwear", "dress", "accessory", "footwear", "other"}
GARMENT_CONDITIONS = {"new", "excellent", "good", "fair", "poor"}
GARMENT_STATUSES = {"active", "archived", "donated", "discarded"}
EVENT_TYPES = {"wash", "stain", "repair", "wear", "inspection"}

class ValidationError(ValueError):
    """Raised when a supplied domain value is invalid."""

class NotFoundError(LookupError):
    """Raised when a requested garment or care event does not exist."""

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def _text(value: Any, field: str, *, required: bool = False, maximum: int = 500) -> str | None:
    if value is None:
        if required:
            raise ValidationError(f"{field} is required")
        return None
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be a string")
    result = value.strip()
    if required and not result:
        raise ValidationError(f"{field} is required")
    if len(result) > maximum:
        raise ValidationError(f"{field} must be at most {maximum} characters")
    return result or ("" if required else None)

def _date(value: Any, field: str, *, default_today: bool = False) -> str | None:
    if value is None or value == "":
        return date.today().isoformat() if default_today else None
    if isinstance(value, datetime):
        value = value.date()
    if isinstance(value, date):
        return value.isoformat()
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be an ISO date (YYYY-MM-DD)")
    try:
        return date.fromisoformat(value.strip()).isoformat()
    except ValueError as exc:
        raise ValidationError(f"{field} must be an ISO date (YYYY-MM-DD)") from exc

def money_to_cents(value: Any, field: str = "cost") -> int:
    if isinstance(value, bool):
        raise ValidationError(f"{field} must be a non-negative monetary amount")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValidationError(f"{field} must be a non-negative monetary amount") from exc
    if not amount.is_finite() or amount < 0 or amount > Decimal("999999999.99"):
        raise ValidationError(f"{field} must be between 0 and 999999999.99")
    return int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def _integer(value: Any, field: str, *, minimum: int, maximum: int) -> int:
    if isinstance(value, bool):
        raise ValidationError(f"{field} must be an integer between {minimum} and {maximum}")
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field} must be an integer between {minimum} and {maximum}") from exc
    if str(value).strip() not in {str(parsed), f"+{parsed}"}:
        raise ValidationError(f"{field} must be a whole number")
    if not minimum <= parsed <= maximum:
        raise ValidationError(f"{field} must be between {minimum} and {maximum}")
    return parsed

GARMENT_FIELDS = {
    "name", "category", "fabric", "condition", "status", "brand", "color",
    "size", "purchase_date", "purchase_price_cents", "care_interval_days", "notes",
}

def validate_garment_payload(payload: Mapping[str, Any], *, partial: bool = False) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        raise ValidationError("garment payload must be a JSON object")
    unknown = set(payload) - GARMENT_FIELDS
    if unknown:
        raise ValidationError(f"unknown garment fields: {', '.join(sorted(unknown))}")
    if partial and not payload:
        raise ValidationError("at least one garment field must be supplied")
    result: dict[str, Any] = {}
    if not partial or "name" in payload:
        result["name"] = _text(payload.get("name"), "name", required=True, maximum=120)
    if not partial or "category" in payload:
        category = _text(payload.get("category", "other"), "category", required=True, maximum=32).lower()
        if category not in GARMENT_CATEGORIES:
            raise ValidationError(f"category must be one of: {', '.join(sorted(GARMENT_CATEGORIES))}")
        result["category"] = category
    if not partial or "fabric" in payload:
        result["fabric"] = _text(payload.get("fabric", "unknown"), "fabric", required=True, maximum=80)
    if not partial or "condition" in payload:
        condition = _text(payload.get("condition", "good"), "condition", required=True, maximum=20).lower()
        if condition not in GARMENT_CONDITIONS:
            raise ValidationError(f"condition must be one of: {', '.join(sorted(GARMENT_CONDITIONS))}")
        result["condition"] = condition
    if not partial or "status" in payload:
        status = _text(payload.get("status", "active"), "status", required=True, maximum=20).lower()
        if status not in GARMENT_STATUSES:
            raise ValidationError(f"status must be one of: {', '.join(sorted(GARMENT_STATUSES))}")
        result["status"] = status
    optional_text = {"brand": 80, "color": 50, "size": 30, "notes": 2000}
    for field, maximum in optional_text.items():
        if not partial or field in payload:
            result[field] = _text(payload.get(field), field, maximum=maximum) or ("" if field == "notes" else None)
    if not partial or "purchase_date" in payload:
        result["purchase_date"] = _date(payload.get("purchase_date"), "purchase_date")
    if not partial or "purchase_price_cents" in payload:
        value = payload.get("purchase_price_cents")
        result["purchase_price_cents"] = None if value is None else _integer(
            value, "purchase_price_cents", minimum=0, maximum=99_999_999_999
        )
    if not partial or "care_interval_days" in payload:
        result["care_interval_days"] = _integer(
            payload.get("care_interval_days", 30), "care_interval_days", minimum=1, maximum=3650
        )
    return result

def validate_event_payload(payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        raise ValidationError("event payload must be a JSON object")
    allowed = {"event_type", "event_date", "description", "cost_cents", "outcome"}
    unknown = set(payload) - allowed
    if unknown:
        raise ValidationError(f"unknown event fields: {', '.join(sorted(unknown))}")
    event_type = _text(payload.get("event_type"), "event_type", required=True, maximum=20).lower()
    if event_type not in EVENT_TYPES:
        raise ValidationError(f"event_type must be one of: {', '.join(sorted(EVENT_TYPES))}")
    cost = payload.get("cost_cents", 0)
    if isinstance(cost, bool):
        raise ValidationError("cost_cents must be a non-negative integer")
    try:
        cost_cents = int(cost)
    except (TypeError, ValueError) as exc:
        raise ValidationError("cost_cents must be a non-negative integer") from exc
    if cost_cents < 0 or str(cost).strip() not in {str(cost_cents), f"+{cost_cents}"}:
        raise ValidationError("cost_cents must be a non-negative integer")
    if cost_cents > 99_999_999_999:
        raise ValidationError("cost_cents is too large")
    return {
        "event_type": event_type,
        "event_date": _date(payload.get("event_date"), "event_date", default_today=True),
        "description": _text(payload.get("description"), "description", required=True, maximum=1000),
        "cost_cents": cost_cents,
        "outcome": _text(payload.get("outcome"), "outcome", maximum=500),
    }

@dataclass(frozen=True)
class Garment:
    id: str
    name: str
    category: str
    fabric: str
    condition: str
    status: str
    brand: str | None
    color: str | None
    size: str | None
    purchase_date: str | None
    purchase_price_cents: int | None
    care_interval_days: int
    notes: str
    created_at: str
    updated_at: str

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Garment":
        return cls(**{field: row[field] for field in cls.__dataclass_fields__})

    def to_dict(self) -> dict[str, Any]:
        return {field: getattr(self, field) for field in self.__dataclass_fields__}

@dataclass(frozen=True)
class CareEvent:
    id: str
    garment_id: str
    event_type: str
    event_date: str
    description: str
    cost_cents: int
    outcome: str | None
    created_at: str

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "CareEvent":
        return cls(**{field: row[field] for field in cls.__dataclass_fields__})

    def to_dict(self) -> dict[str, Any]:
        return {field: getattr(self, field) for field in self.__dataclass_fields__}

def new_id() -> str:
    return str(uuid4())


@dataclass
class ProjectRecord:
    """Compatibility model retained for callers of the initial generic scaffold."""

    data: dict[str, Any]
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        if not isinstance(self.data, dict) or not self.data:
            raise ValueError("data must be a non-empty dictionary")
