"""Repair triage tests."""

from patch_personal_textile_and_clothing_healthkeeper.recommendations import recommend_repair

def test_button_repair_returns_basic_skill_advice():
    result = recommend_repair("button")
    assert result["known_issue"] is True
    assert result["skill"] == "basic"

def test_unknown_issue_requires_assessment():
    assert recommend_repair("unknown defect")["decision"] == "professional_assessment"

def test_replacement_comparison_uses_supplied_cost_estimates():
    result = recommend_repair(
        "zipper", estimated_repair_cost_cents=8000, replacement_cost_cents=5000
    )
    assert result["decision"] == "replacement_may_be_more_economical"
