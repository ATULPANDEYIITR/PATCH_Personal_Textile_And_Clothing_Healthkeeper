"""Compatibility facade for repair triage."""

from patch_personal_textile_and_clothing_healthkeeper.recommendations import recommend_repair

__all__ = ["recommend_repair"]

def health_check():
    return {"module": "repair_recommendations", "status": "ok"}
