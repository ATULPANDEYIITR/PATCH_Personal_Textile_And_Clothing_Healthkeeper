"""repair_recommendations module for PATCH_Personal_Textile_And_Clothing_Healthkeeper.

Project purpose: Maintains a household clothing-care record covering washing instructions, stains, repairs and fabric-specific maintenance, helping garments last longer.

This module is an extension point for the domain capability represented by
its filename. Keep business rules here and expose stable functions to the
service layer. Validate inputs at module boundaries.
"""
from __future__ import annotations

def validate_payload(payload: dict) -> dict:
    """Return a defensive copy of a non-empty mapping."""
    if not isinstance(payload, dict) or not payload:
        raise ValueError("payload must be a non-empty dictionary")
    return dict(payload)

def health_check() -> dict:
    """Return a minimal status response."""
    return {"module": "repair_recommendations", "status": "ok"}
