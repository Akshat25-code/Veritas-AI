from dataclasses import dataclass, field
from typing import List, Dict


@dataclass
class SkepticCritique:
    """
    Structured critique produced by SkepticAgent.
    """

    biases: Dict[str, int] = field(default_factory=lambda: {
        "political": 0,
        "emotional": 0,
        "corporate": 0,
    })
    logical_fallacies: List[str] = field(default_factory=list)
    missing_context: List[str] = field(default_factory=list)
    source_warnings: List[Dict[str, str]] = field(default_factory=list)  # {source_id, issue}
    overall_risk: str = "medium"  # low|medium|high
    critique_markdown: str = ""
