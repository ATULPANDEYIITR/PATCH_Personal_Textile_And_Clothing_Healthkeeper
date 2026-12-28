"""Compatibility facade for garment-condition validation."""

from patch_personal_textile_and_clothing_healthkeeper.models import (
    GARMENT_CONDITIONS,
    ValidationError,
)

def validate_condition(condition):
    if not isinstance(condition, str) or condition.strip().casefold() not in GARMENT_CONDITIONS:
        raise ValidationError("condition is not supported")
    return condition.strip().casefold()

def health_check():
    return {"module": "garment_condition", "status": "ok"}
