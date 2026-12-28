"""Fabric and stain guidance tests."""

from patch_personal_textile_and_clothing_healthkeeper.care_rules import care_guidance, stain_guidance

def test_wool_care_guidance_includes_drying_and_label_precedence():
    result = care_guidance("wool")
    assert result["known_fabric"] is True
    assert "dry flat" in result["guidance"]["dry"]
    assert "care label" in result["warning"]

def test_alias_resolves_to_fabric_guide():
    assert care_guidance("merino")["known_fabric"] is True

def test_unknown_fabric_does_not_invent_instructions():
    result = care_guidance("mystery fibre")
    assert result["known_fabric"] is False
    assert result["guidance"] is None

def test_unknown_stain_advice_avoids_chemical_mixing():
    result = stain_guidance("unclassified")
    assert result["stain_type"] == "unclassified"
    assert "Never mix" in result["caution"]
