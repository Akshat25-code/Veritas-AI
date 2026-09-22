import pytest
from utils.evidential_math import calculate_evidential_scores, get_tier_weight, TIER_WEIGHTS


def test_tier_weights():
    assert get_tier_weight("S") == 1.00
    assert get_tier_weight("A") == 0.85
    assert get_tier_weight("B") == 0.70
    assert get_tier_weight("C") == 0.50
    assert get_tier_weight("D") == 0.25
    assert get_tier_weight("F") == 0.05
    # Default fallback
    assert get_tier_weight("UNKNOWN") == 0.50
    assert get_tier_weight(None) == 0.50


def test_empty_evidence():
    res = calculate_evidential_scores([])
    assert res["truth_score"] == 50
    assert res["confidence_score"] == 20
    assert res["epistemic_uncertainty"] == 1.0
    assert res["verdict_classification"] == "INSUFFICIENT_EVIDENCE"
    assert res["total_weight"] == 0.0


def test_unanimous_support():
    evidence = [
        {"name": "Nature", "tier": "S", "stance": "supports"},
        {"name": "Science", "tier": "S", "stance": "supports"},
        {"name": "WHO", "tier": "A", "stance": "supports"},
    ]
    res = calculate_evidential_scores(evidence)
    assert res["truth_score"] >= 90
    assert res["confidence_score"] >= 80
    assert res["epistemic_uncertainty"] <= 0.2
    assert res["verdict_classification"] == "VERIFIED_TRUE"
    assert res["stance_counts"]["supports"] == 3
    assert res["stance_counts"]["refutes"] == 0


def test_unanimous_refutation():
    evidence = [
        {"name": "NASA", "tier": "S", "stance": "refutes"},
        {"name": "ESA", "tier": "S", "stance": "refutes"},
        {"name": "Britannica", "tier": "A", "stance": "refutes"},
    ]
    res = calculate_evidential_scores(evidence)
    assert res["truth_score"] <= 10
    assert res["confidence_score"] >= 80
    assert res["verdict_classification"] == "VERIFIED_FALSE"
    assert res["stance_counts"]["refutes"] == 3


def test_conflicting_evidence():
    evidence = [
        {"name": "Source A", "tier": "S", "stance": "supports"},
        {"name": "Source B", "tier": "S", "stance": "refutes"},
    ]
    res = calculate_evidential_scores(evidence)
    # Balanced evidence should hover around 50
    assert 45 <= res["truth_score"] <= 55
    # Disputed evidence should have higher epistemic uncertainty
    assert res["epistemic_uncertainty"] >= 0.4
    assert res["verdict_classification"] == "DISPUTED_EVIDENCE"


def test_tier_weight_dominance():
    # S-tier refute should outweigh C-tier and D-tier supports
    evidence = [
        {"name": "Nature", "tier": "S", "stance": "refutes"},     # weight 1.00
        {"name": "Blog A", "tier": "D", "stance": "supports"},     # weight 0.25
        {"name": "Forum Post", "tier": "F", "stance": "supports"}, # weight 0.05
    ]
    res = calculate_evidential_scores(evidence)
    # The S-tier refutation should drive the score below neutral
    assert res["truth_score"] < 50
    assert res["weighted_refute"] > res["weighted_support"]


def test_sources_tier_lookup_by_url():
    evidence = [
        {"name": "NIH Paper", "url": "https://nih.gov/study", "stance": "supports"},
    ]
    sources_tier = [
        {"name": "NIH", "url": "https://nih.gov/study", "tier": "S"}
    ]
    res = calculate_evidential_scores(evidence, sources_tier=sources_tier)
    assert res["total_weight"] == 1.00
    assert res["truth_score"] == 100
