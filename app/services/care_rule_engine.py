"""Compatibility facade for fabric and stain-care recommendations."""

from patch_personal_textile_and_clothing_healthkeeper.care_rules import care_guidance, stain_guidance

__all__ = ["care_guidance", "stain_guidance"]

def health_check():
    return {"module": "care_rule_engine", "status": "ok"}
