"""
Evidential Math Engine for Veritas.

Calculates deterministic truth indices, confidence scores, and epistemic uncertainty
from structured evidence items and their respective trust tiers.
Adheres to the architectural rule: "Math in Python, Interpretation in LLM".
"""

from typing import List, Dict, Any, Optional

# Deterministic source tier weights
TIER_WEIGHTS: Dict[str, float] = {
    "S": 1.00,  # Peer-reviewed literature, primary empirical databases, official registries
    "A": 0.85,  # Verified reference encyclopedias, official government/health bodies
    "B": 0.70,  # Established international wire services, authoritative fact-checkers
    "C": 0.50,  # Mainstream commercial media, established trade publications
    "D": 0.25,  # Regional press, opinion columns, corporate blogs
    "F": 0.05,  # User-generated social media, video platforms, unvetted forums
}

STANCE_VALUES: Dict[str, float] = {
    "supports": 1.0,
    "refutes": -1.0,
    "neutral": 0.0,
}


def get_tier_weight(tier: Optional[str]) -> float:
    """Return numeric weight for a given tier label."""
    if not tier:
        return TIER_WEIGHTS["C"]
    return TIER_WEIGHTS.get(tier.upper().strip(), TIER_WEIGHTS["C"])


def calculate_evidential_scores(
    evidence_items: List[Dict[str, Any]],
    sources_tier: Optional[List[Dict[str, Any]]] = None,
    coverage_threshold: float = 2.5
) -> Dict[str, Any]:
    """
    Deterministically computes truth score, confidence score, and epistemic uncertainty
    from a list of evidence items.

    Each evidence item may have:
      - 'stance': 'supports' | 'refutes' | 'neutral'
      - 'tier': 'S' | 'A' | 'B' | 'C' | 'D' | 'F' (or matched via url in sources_tier)
      - 'name': str
      - 'url': str
    """
    # Build URL to tier lookup if sources_tier provided
    tier_by_url: Dict[str, str] = {}
    if sources_tier:
        for s in sources_tier:
            url = s.get("url", "").strip().lower()
            if url and "tier" in s:
                tier_by_url[url] = s["tier"]

    stance_counts = {"supports": 0, "refutes": 0, "neutral": 0}
    weighted_support = 0.0
    weighted_refute = 0.0
    weighted_neutral = 0.0
    total_weight = 0.0

    for item in evidence_items:
        raw_stance = str(item.get("stance", "neutral")).strip().lower()
        if raw_stance not in STANCE_VALUES:
            raw_stance = "neutral"
        stance_counts[raw_stance] += 1

        # Determine tier
        tier = item.get("tier")
        if not tier and item.get("url"):
            tier = tier_by_url.get(item["url"].strip().lower())
        weight = get_tier_weight(tier)
        total_weight += weight

        if raw_stance == "supports":
            weighted_support += weight
        elif raw_stance == "refutes":
            weighted_refute += weight
        else:
            weighted_neutral += weight

    # Fallback if no evidence provided
    if total_weight <= 0.0 or len(evidence_items) == 0:
        return {
            "truth_score": 50,
            "confidence_score": 20,
            "epistemic_uncertainty": 1.0,
            "verdict_classification": "INSUFFICIENT_EVIDENCE",
            "stance_counts": stance_counts,
            "weighted_support": 0.0,
            "weighted_refute": 0.0,
            "weighted_neutral": 0.0,
            "total_weight": 0.0,
            "consensus_ratio": 0.0,
        }

    # Net balance in range [-1.0, +1.0]
    # Neutral weight dampens extreme swings
    effective_total = weighted_support + weighted_refute + (weighted_neutral * 0.5)
    if effective_total > 0:
        net_balance = (weighted_support - weighted_refute) / effective_total
    else:
        net_balance = 0.0

    # Truth score: 50 is neutral, 100 is fully supported, 0 is fully refuted
    raw_score = 50.0 + (50.0 * net_balance)
    truth_score = max(0, min(100, int(round(raw_score))))

    # Coverage factor: how much total authoritative weight we gathered vs threshold
    coverage = min(1.0, total_weight / coverage_threshold)

    # Conflict factor: how strongly evidence disagrees with each other
    # High if both weighted_support and weighted_refute are large
    conflict_ratio = 0.0
    if (weighted_support + weighted_refute) > 0:
        conflict_ratio = (2.0 * min(weighted_support, weighted_refute)) / (weighted_support + weighted_refute)

    # Epistemic uncertainty: increases with low coverage and high conflict
    epistemic_uncertainty = round((1.0 - coverage) * 0.5 + conflict_ratio * 0.5, 3)
    epistemic_uncertainty = max(0.0, min(1.0, epistemic_uncertainty))

    # Confidence score: proportional to coverage, penalized by conflict
    raw_confidence = coverage * (1.0 - 0.6 * conflict_ratio) * 100.0
    # Minimum confidence floor based on source count
    min_floor = min(40, len(evidence_items) * 10)
    confidence_score = max(min_floor, min(100, int(round(raw_confidence))))

    # Categorical classification
    if truth_score >= 80 and confidence_score >= 50:
        classification = "VERIFIED_TRUE"
    elif truth_score >= 60:
        classification = "MOSTLY_TRUE"
    elif truth_score <= 20 and confidence_score >= 50:
        classification = "VERIFIED_FALSE"
    elif truth_score <= 40:
        classification = "MOSTLY_FALSE"
    elif conflict_ratio >= 0.5:
        classification = "DISPUTED_EVIDENCE"
    else:
        classification = "PARTIALLY_TRUE_OR_NEUTRAL"

    return {
        "truth_score": truth_score,
        "confidence_score": confidence_score,
        "epistemic_uncertainty": epistemic_uncertainty,
        "verdict_classification": classification,
        "stance_counts": stance_counts,
        "weighted_support": round(weighted_support, 3),
        "weighted_refute": round(weighted_refute, 3),
        "weighted_neutral": round(weighted_neutral, 3),
        "total_weight": round(total_weight, 3),
        "consensus_ratio": round(1.0 - conflict_ratio, 3),
    }
