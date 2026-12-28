"""Practical repair triage guidance for common garment defects."""

from __future__ import annotations

from typing import Any

REPAIR_GUIDANCE: dict[str, dict[str, Any]] = {
    "seam": {
        "action": "Inspect seam allowance and thread condition; a small open seam is often suitable for stitching.",
        "skill": "basic",
        "priority": "normal",
    },
    "button": {
        "action": "Replace or reattach the button using matching thread and reinforce the attachment.",
        "skill": "basic",
        "priority": "low",
    },
    "hem": {
        "action": "Check the fabric edge and restore the hem with a stitch appropriate to the fabric.",
        "skill": "basic",
        "priority": "normal",
    },
    "zipper": {
        "action": "Check the slider, teeth and stops; replace the zipper if the teeth or tape are damaged.",
        "skill": "intermediate",
        "priority": "normal",
    },
    "hole": {
        "action": "Stabilise the surrounding fabric and choose a patch or repair stitch suitable for the material.",
        "skill": "intermediate",
        "priority": "high",
    },
    "lining": {
        "action": "Inspect lining attachment points and repair the detached or torn section without stressing the shell fabric.",
        "skill": "intermediate",
        "priority": "normal",
    },
    "pilling": {
        "action": "Use a fabric-appropriate de-pilling tool gently; test a hidden area and avoid thin or loosely woven sections.",
        "skill": "basic",
        "priority": "low",
    },
}

def recommend_repair(
    issue: str,
    *,
    condition: str = "good",
    estimated_repair_cost_cents: int | None = None,
    replacement_cost_cents: int | None = None,
) -> dict[str, Any]:
    """Suggest a repair route without claiming a guaranteed cost or outcome."""
    key = issue.strip().casefold() if isinstance(issue, str) else ""
    guide = REPAIR_GUIDANCE.get(key)
    if guide is None:
        return {
            "issue": key or "unknown",
            "known_issue": False,
            "recommendation": "Have the garment assessed by a repair professional before attempting a repair.",
            "priority": "assessment",
            "decision": "professional_assessment",
        }
    decision = "repair_assessment"
    if condition == "poor":
        decision = "compare_repair_and_replacement"
    if estimated_repair_cost_cents is not None and replacement_cost_cents is not None:
        if min(estimated_repair_cost_cents, replacement_cost_cents) < 0:
            raise ValueError("cost estimates must be non-negative")
        if estimated_repair_cost_cents > replacement_cost_cents:
            decision = "replacement_may_be_more_economical"
        else:
            decision = "repair_cost_is_lower_than_replacement_estimate"
    return {
        "issue": key,
        "known_issue": True,
        **guide,
        "decision": decision,
        "costs_are_estimates": True,
    }
