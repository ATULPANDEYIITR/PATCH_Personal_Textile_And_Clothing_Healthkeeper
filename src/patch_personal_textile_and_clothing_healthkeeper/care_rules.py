"""Fabric-aware care guidance and conservative stain-handling advice."""

from __future__ import annotations

from typing import Any

CARE_GUIDES: dict[str, dict[str, Any]] = {
    "cotton": {
        "wash": "Wash with like colours using the garment-label temperature; cold or cool cycles help reduce colour loss.",
        "dry": "Line dry where practical; use low heat only when the care label permits.",
        "iron": "Iron while slightly damp or use the label-recommended setting.",
        "notes": "Pre-treat visible marks and avoid overloading the washer.",
    },
    "linen": {
        "wash": "Use a gentle cycle and cool water unless the care label says otherwise.",
        "dry": "Air dry and reshape while damp to reduce excessive creasing.",
        "iron": "Iron while damp using the label-recommended setting.",
        "notes": "Linen can crease naturally; avoid aggressive wringing.",
    },
    "wool": {
        "wash": "Use a wool programme or hand wash only when the care label allows; avoid sudden temperature changes.",
        "dry": "Remove excess water gently and dry flat away from direct heat.",
        "iron": "Use a low-temperature setting with a pressing cloth if permitted.",
        "notes": "Do not wring or hang a wet wool garment; check for moth damage during storage.",
    },
    "silk": {
        "wash": "Follow the care label carefully; many silk garments require professional cleaning or a brief cool hand wash.",
        "dry": "Air dry in shade and avoid direct sunlight.",
        "iron": "Use the lowest suitable setting on the reverse side with a pressing cloth.",
        "notes": "Avoid bleach, prolonged soaking and rubbing.",
    },
    "polyester": {
        "wash": "Use a cool or warm gentle cycle and wash with similar colours.",
        "dry": "Air dry or tumble dry on low only when the label permits.",
        "iron": "Use low heat; excessive heat can damage synthetic fibres.",
        "notes": "Avoid high dryer temperatures and direct high heat.",
    },
    "denim": {
        "wash": "Turn inside out and wash with similar colours in cool water when cleaning is needed.",
        "dry": "Air dry to help preserve shape and reduce shrinkage.",
        "iron": "Use a moderate setting if required and permitted by the label.",
        "notes": "Wash less frequently when practical and treat local stains promptly.",
    },
    "viscose": {
        "wash": "Check the care label; use a delicate cool wash only when machine washing is permitted.",
        "dry": "Reshape carefully and dry flat or hang as directed by the label.",
        "iron": "Use low heat while slightly damp if the label permits.",
        "notes": "The fibre can weaken when wet; avoid twisting or rough handling.",
    },
    "leather": {
        "wash": "Do not machine wash; follow the maker's cleaning instructions or consult a leather-care specialist.",
        "dry": "Air dry naturally away from radiators and direct sunlight.",
        "iron": "Do not iron directly.",
        "notes": "Test any approved conditioner on an inconspicuous area first.",
    },
}

_ALIASES = {
    "wool blend": "wool",
    "merino": "wool",
    "silk blend": "silk",
    "poly": "polyester",
    "microfiber": "polyester",
    "viscose rayon": "viscose",
}

def care_guidance(fabric: str) -> dict[str, Any]:
    """Return general guidance; the sewn-in care label always takes precedence."""
    if not isinstance(fabric, str) or not fabric.strip():
        key = ""
    else:
        key = fabric.strip().casefold()
    key = _ALIASES.get(key, key)
    guide = CARE_GUIDES.get(key)
    if guide is None:
        return {
            "fabric": fabric,
            "known_fabric": False,
            "guidance": None,
            "warning": "Fabric not recognised. Follow the garment care label or ask a qualified cleaner.",
        }
    return {
        "fabric": fabric,
        "known_fabric": True,
        "guidance": dict(guide),
        "warning": "General guidance only. The garment manufacturer's care label takes precedence.",
    }

def stain_guidance(stain_type: str) -> dict[str, str]:
    """Return low-risk first-response guidance without prescribing chemicals."""
    key = stain_type.strip().casefold() if isinstance(stain_type, str) else ""
    advice = {
        "water-based": "Blot gently with a clean absorbent cloth; avoid rubbing and check the care label before further treatment.",
        "oil-based": "Lift excess residue carefully without spreading it; check the care label before using any treatment product.",
        "protein": "Avoid heat until the mark has been assessed; blot gently and follow the fabric care instructions.",
        "ink": "Avoid rubbing or heat, which can spread or set the mark; seek fabric-specific advice for delicate materials.",
        "unknown": "Blot rather than rub, avoid heat and mixing cleaning products, and seek professional advice for delicate or valuable garments.",
    }
    return {
        "stain_type": key or "unknown",
        "first_response": advice.get(key, advice["unknown"]),
        "caution": "Test any permitted treatment on a hidden area first. Never mix cleaning products.",
    }
