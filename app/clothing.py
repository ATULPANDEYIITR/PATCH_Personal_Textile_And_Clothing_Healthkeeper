"""Compatibility facade for garment payload validation."""

from patch_personal_textile_and_clothing_healthkeeper.models import validate_garment_payload

def validate_payload(payload):
    return validate_garment_payload(payload)

def health_check():
    return {"module": "clothing", "status": "ok"}
