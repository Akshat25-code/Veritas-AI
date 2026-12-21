"""
Atomic Proposition Deconstructor for Tattvya AI 4.0.

Decomposes complex multi-faceted claims into independent, atomic propositions
so that partial truths and mixed claims can be evaluated without binary distortion.
"""

import os
import json
import re
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from utils.prompt_loader import load_prompt


class ClaimDeconstructor:
    """Decomposes a compound factual claim into atomic, testable propositions."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(
                'models/gemini-1.5-pro-latest',
                generation_config={"response_mime_type": "application/json"}
            )
        else:
            self.model = None

    def deconstruct(self, claim: str) -> List[Dict[str, Any]]:
        """
        Deconstructs claim into a list of atomic propositions:
        [
          {
            "id": "P1",
            "statement": "...",
            "domain": "biomedical|legal_governance|...",
            "importance_weight": 0.5
          }
        ]
        """
        claim_clean = claim.strip()
        if not claim_clean:
            return []

        if not self.model:
            return self._heuristic_deconstruct(claim_clean)

        try:
            prompt = load_prompt("deconstructor", claim=claim_clean)
            response = self.model.generate_content(prompt)
            data = json.loads(response.text)
            propositions = data.get("atomic_propositions", [])
            if propositions and isinstance(propositions, list):
                return propositions
            return self._heuristic_deconstruct(claim_clean)
        except Exception:
            return self._heuristic_deconstruct(claim_clean)

    def _heuristic_deconstruct(self, claim: str) -> List[Dict[str, Any]]:
        """
        Rule-based clause splitter when offline or without an API key.
        Splits on conjunctions and relative clauses (' and ', ' while ', ' which ', ' but ').
        """
        # Split on sentence boundaries and primary conjunctions
        pattern = r"\s+(?:and|which|while|whereas|but)\s+"
        clauses = re.split(pattern, claim, flags=re.IGNORECASE)
        clauses = [c.strip().rstrip(".,;") for c in clauses if len(c.strip()) > 8]

        if len(clauses) <= 1:
            return [{
                "id": "P1",
                "statement": claim.rstrip(".,?"),
                "domain": "general",
                "importance_weight": 1.0
            }]

        weight = round(1.0 / len(clauses), 2)
        propositions = []
        for idx, clause in enumerate(clauses[:4]):
            propositions.append({
                "id": f"P{idx + 1}",
                "statement": clause,
                "domain": "general",
                "importance_weight": weight
            })
        return propositions
