"""Compatibility facade for lifecycle analytics."""

from patch_personal_textile_and_clothing_healthkeeper.analytics import lifecycle_report

__all__ = ["lifecycle_report"]

def health_check():
    return {"module": "clothing_lifecycle", "status": "ok"}
