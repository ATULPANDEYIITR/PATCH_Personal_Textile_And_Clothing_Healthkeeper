"""Domain validation tests."""

import pytest

from patch_personal_textile_and_clothing_healthkeeper.models import (
    ValidationError, money_to_cents, validate_event_payload, validate_garment_payload,
)

def test_garment_defaults_and_normalizes_values():
    garment = validate_garment_payload({"name": "  Linen shirt ", "fabric": "linen"})
    assert garment["name"] == "Linen shirt"
    assert garment["category"] == "other"
    assert garment["care_interval_days"] == 30

@pytest.mark.parametrize("payload", [
    {"name": "", "fabric": "cotton"},
    {"name": "A" * 121, "fabric": "cotton"},
    {"name": "Shirt", "fabric": "cotton", "condition": "unknown"},
    {"name": "Shirt", "fabric": "cotton", "surprise": True},
    {"name": "Shirt", "fabric": "cotton", "care_interval_days": 0},
])
def test_invalid_garment_payloads_are_rejected(payload):
    with pytest.raises(ValidationError):
        validate_garment_payload(payload)

def test_partial_update_requires_at_least_one_known_field():
    with pytest.raises(ValidationError):
        validate_garment_payload({}, partial=True)

def test_money_is_rounded_to_cents_and_rejects_negative_values():
    assert money_to_cents("12.345") == 1235
    with pytest.raises(ValidationError):
        money_to_cents("-0.01")

def test_event_validation_defaults_date_and_cost():
    event = validate_event_payload({"event_type": "wash", "description": "Cold wash"})
    assert event["cost_cents"] == 0
    assert len(event["event_date"]) == 10
