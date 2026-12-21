"""
Specialist Router for Tattvya AI 4.0.

Dynamically maps an input claim or atomic proposition to relevant domain taxonomies
and selects the top matching specialized agent personas from the agency-agents registry.
"""

from typing import List, Dict, Tuple, Optional
import re
from agents.specialist_registry import GLOBAL_SPECIALIST_REGISTRY, AgentPersona

# Domain taxonomy and representative trigger keywords
DOMAIN_KEYWORDS: Dict[str, List[str]] = {
    "biomedical": [
        "virus", "vaccine", "covid", "disease", "health", "cancer", "dna", "rna",
        "medical", "medicine", "drug", "clinical", "hospital", "doctor", "pathogen",
        "mortality", "infection", "immune", "biology", "longevity", "fasting", "diet"
    ],
    "legal_governance": [
        "law", "court", "legal", "constitution", "statute", "treaty", "compliance",
        "regulation", "bill", "congress", "senate", "judge", "attorney", "verdict",
        "sanctions", "governance", "sovereignty", "rights"
    ],
    "financial_economic": [
        "economy", "inflation", "market", "stock", "tax", "gdp", "interest", "bank",
        "pricing", "currency", "crypto", "revenue", "fiscal", "debt", "tariff", "trade"
    ],
    "history_culture": [
        "century", "ancient", "war", "empire", "dynasty", "historical", "archaeology",
        "president", "king", "revolution", "artifact", "medieval", "colony", "timeline",
        "reparations", "versailles", "wwi", "wwii", "historic", "renaissance"
    ],
    "technology_ai_crypto": [
        "ai", "model", "llm", "software", "algorithm", "blockchain", "bitcoin",
        "cybersecurity", "quantum", "neural", "computer", "hack", "data", "cloud"
    ],
    "physics_astronomy": [
        "space", "earth", "planet", "orbit", "moon", "gravity", "physics", "solar",
        "galaxy", "star", "telescope", "quantum", "temperature", "energy", "climate"
    ],
}

# Preferred canonical personas for primary domains (fallback anchors)
DOMAIN_CANONICAL_SPECIALISTS: Dict[str, List[str]] = {
    "biomedical": ["healthcare-marketing-compliance", "academic-anthropologist"],
    "legal_governance": ["compliance-auditor", "legal-document-review"],
    "financial_economic": ["business-strategist", "specialized-pricing-analyst"],
    "history_culture": ["academic-historian", "academic-narratologist"],
    "technology_ai_crypto": ["specialized-model-qa", "blockchain-security-auditor"],
    "physics_astronomy": ["specialized-civil-engineer", "academic-geographer"],
}


class SpecialistRouter:
    """Classifies claims and selects the most relevant domain specialists from agency-agents."""

    def __init__(self, registry=None):
        self.registry = registry or GLOBAL_SPECIALIST_REGISTRY

    def classify_domain(self, claim: str) -> Tuple[str, float]:
        """
        Determines the primary domain of a claim based on keyword density and year detection.
        Returns (domain_name, confidence_score_0_to_1).
        """
        tokens = set(re.findall(r"\w+", claim.lower()))
        scores: Dict[str, int] = {}

        for domain, keywords in DOMAIN_KEYWORDS.items():
            overlap = sum(1 for kw in keywords if kw in tokens or any(kw in tok for tok in tokens))
            scores[domain] = overlap

        # Detect historical 4-digit years (e.g. 1919, 1789, 1865, 1492)
        if re.search(r"\b(1[0-9]{3}|20[0-1][0-9])\b", claim):
            scores["history_culture"] = scores.get("history_culture", 0) + 2

        best_domain = max(scores, key=scores.get)
        best_count = scores[best_domain]

        if best_count == 0:
            return "general", 0.3
        
        confidence = min(1.0, 0.4 + (best_count * 0.2))
        return best_domain, confidence

    def select_specialists(self, claim: str, max_agents: int = 2) -> List[AgentPersona]:
        """
        Selects top specialist agent personas for the given claim.
        1. Uses domain taxonomy search.
        2. Blends with specific keyword search in agency-agents catalog.
        """
        primary_domain, _ = self.classify_domain(claim)
        specialists: List[AgentPersona] = []
        seen_ids = set()

        # Step 1: Direct keyword search in registry
        direct_matches = self.registry.search(claim, top_k=max_agents)
        for p in direct_matches:
            if p.id not in seen_ids:
                specialists.append(p)
                seen_ids.add(p.id)

        # Step 2: Fill remaining slots with domain canonical specialists
        if len(specialists) < max_agents and primary_domain in DOMAIN_CANONICAL_SPECIALISTS:
            for canon_stem in DOMAIN_CANONICAL_SPECIALISTS[primary_domain]:
                p = self.registry.get_persona(canon_stem)
                if p and p.id not in seen_ids:
                    specialists.append(p)
                    seen_ids.add(p.id)
                if len(specialists) >= max_agents:
                    break

        # Step 3: Default anchors if still empty
        if not specialists:
            for fallback_stem in ["academic-historian", "specialized-model-qa"]:
                p = self.registry.get_persona(fallback_stem)
                if p and p.id not in seen_ids:
                    specialists.append(p)
                    seen_ids.add(p.id)
                if len(specialists) >= max_agents:
                    break

        return specialists[:max_agents]


GLOBAL_SPECIALIST_ROUTER = SpecialistRouter()
