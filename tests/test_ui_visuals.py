import pytest
from utils.visuals import Visualizer


def test_render_source_tier_badge():
    s_badge = Visualizer.render_source_tier_badge("S")
    assert "Tier S" in s_badge
    assert "Peer-Reviewed" in s_badge

    f_badge = Visualizer.render_source_tier_badge("F")
    assert "Tier F" in f_badge
    assert "Unvetted" in f_badge


def test_render_proposition_card():
    prop = {"id": "P1", "statement": "Water boils at 100C at sea level", "importance_weight": 0.5}
    nli = {"status": "VERIFIED_TRUE", "confidence": 95, "reasoning": "Standard thermodynamic law"}
    
    html = Visualizer.render_proposition_card(prop, nli)
    assert "P1" in html
    assert "Water boils at 100C" in html
    assert "VERIFIED TRUE" in html
    assert "95%" in html


def test_render_evidentiary_void_banner():
    void_props = [{"id": "P2", "statement": "Aliens built pyramids"}]
    banner = Visualizer.render_evidentiary_void_banner(void_props)
    assert "Evidentiary Void Detected" in banner
    assert "Aliens built pyramids" in banner

    empty_banner = Visualizer.render_evidentiary_void_banner([])
    assert empty_banner == ""


def test_render_specialist_cards():
    specialists = [{
        "specialist_name": "Chief Medical Officer",
        "domain": "Biomedical",
        "recommended_stance": "refutes",
        "assessment": "No clinical trial supports this formulation."
    }]
    cards = Visualizer.render_specialist_cards(specialists)
    assert "Chief Medical Officer" in cards
    assert "Biomedical" in cards
    assert "REFUTES" in cards
