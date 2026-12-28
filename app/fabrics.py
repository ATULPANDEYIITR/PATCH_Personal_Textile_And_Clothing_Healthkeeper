"""Compatibility facade for fabric-care guidance."""

from patch_personal_textile_and_clothing_healthkeeper.care_rules import CARE_GUIDES, care_guidance

__all__ = ["CARE_GUIDES", "care_guidance"]

def health_check():
    return {"module": "fabrics", "status": "ok"}
