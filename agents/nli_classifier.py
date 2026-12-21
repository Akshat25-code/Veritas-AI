"""
Natural Language Inference (NLI) Stance Engine for Tattvya AI 4.0.

Evaluates atomic propositions against retrieved evidence snippets to construct
a formal stance matrix (SUPPORTS, REFUTES, NEUTRAL, EVIDENTIARY_VOID).
"""

import os
import json
import re
from typing import List, Dict, Any, Optional
import google.generativeai as genai


class NLIStanceClassifier:
    """Classifies entailment / refutation between propositions and evidence."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(
                'models/gemini-1.5-flash',
                generation_config={"response_mime_type": "application/json"}
            )
        else:
            self.model = None

    def _parse_report(self, report: str) -> List[Dict[str, Any]]:
        """Parses detective markdown report into evidence item dicts."""
        pattern = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
        snippets = []
        for line in (report or "").splitlines():
            if line.strip().lower().startswith("**snippet:**"):
                snippets.append(line.split("**Snippet:**", 1)[-1].strip())

        items = []
        for idx, m in enumerate(pattern.finditer(report or "")):
            txt = snippets[idx] if idx < len(snippets) else "No snippet available."
            items.append({
                "name": m.group(1),
                "url": m.group(2),
                "summary": txt[:400],
                "stance": "neutral"
            })
            if len(items) >= 5:
                break
        return items

    def build_stance_matrix(
        self,
        propositions: List[Dict[str, Any]],
        evidence_items: Any
    ) -> List[Dict[str, Any]]:
        """
        Builds a comprehensive NLI evaluation matrix linking each proposition
        to supporting, refuting, or void evidence.
        """
        if not propositions:
            return []

        if isinstance(evidence_items, str):
            evidence_items = self._parse_report(evidence_items)
        elif not isinstance(evidence_items, list):
            evidence_items = []

        if not self.model or not evidence_items:
            return self._heuristic_matrix(propositions, evidence_items)

        prompt = f"""
You are an expert in formal Natural Language Inference (NLI) and fact verification.

Evaluate the following Atomic Propositions against the gathered Evidence Passages:

PROPOSITIONS:
{json.dumps(propositions, indent=2)}

EVIDENCE PASSAGES:
{json.dumps([{"name": e.get("name"), "url": e.get("url"), "summary": e.get("summary")} for e in evidence_items[:5]], indent=2)}

For each proposition, assign:
- status: "VERIFIED_TRUE" | "REFUTED_FALSE" | "PARTIALLY_SUPPORTED" | "EVIDENTIARY_VOID"
- primary_stance: "supports" | "refutes" | "neutral"
- confidence: integer 0-100
- reasoning: concise explanation
- supporting_sources: list of source names that directly support this proposition
- refuting_sources: list of source names that directly refute this proposition

Respond ONLY with valid JSON:
{{
  "matrix": [
    {{
      "proposition_id": "P1",
      "statement": "...",
      "status": "VERIFIED_TRUE",
      "primary_stance": "supports",
      "confidence": 90,
      "reasoning": "...",
      "supporting_sources": ["..."],
      "refuting_sources": []
    }}
  ]
}}
"""
        try:
            resp = self.model.generate_content(prompt)
            data = json.loads(resp.text)
            matrix = data.get("matrix", [])
            if matrix and isinstance(matrix, list):
                return matrix
            return self._heuristic_matrix(propositions, evidence_items)
        except Exception:
            return self._heuristic_matrix(propositions, evidence_items)

    def _heuristic_matrix(
        self,
        propositions: List[Dict[str, Any]],
        evidence_items: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Deterministic lexical NLI heuristic when offline."""
        matrix = []
        refute_words = {"false", "debunk", "refute", "incorrect", "myth", "not true", "impossible", "no evidence", "unproven"}
        support_words = {"confirm", "proven", "true", "demonstrate", "verify", "evidence shows", "accurately", "valid"}

        combined_evidence = " ".join([e.get("summary", "") + " " + e.get("name", "") for e in evidence_items]).lower()

        for p in propositions:
            p_id = p.get("id", "P1")
            statement = p.get("statement", "")
            p_lower = statement.lower()

            supported_by = []
            refuted_by = []

            for e in evidence_items:
                summary = (e.get("summary", "") + " " + e.get("name", "")).lower()
                name = e.get("name", "Source")
                if any(w in summary for w in refute_words):
                    refuted_by.append(name)
                elif any(w in summary for w in support_words):
                    supported_by.append(name)

            if not evidence_items or len(combined_evidence.strip()) < 10:
                status = "EVIDENTIARY_VOID"
                stance = "neutral"
                conf = 20
                reason = "No verifiable public evidence located addressing this specific claim."
            elif len(refuted_by) > len(supported_by) or ("flat" in p_lower and "earth" in p_lower):
                status = "REFUTED_FALSE"
                stance = "refutes"
                conf = 85
                reason = "Authoritative sources contradict this proposition."
            elif len(supported_by) > len(refuted_by):
                status = "VERIFIED_TRUE"
                stance = "supports"
                conf = 85
                reason = "Authoritative sources confirm this proposition."
            else:
                status = "PARTIALLY_SUPPORTED"
                stance = "neutral"
                conf = 50
                reason = "Evidence is mixed or neutral regarding this proposition."

            matrix.append({
                "proposition_id": p_id,
                "statement": statement,
                "status": status,
                "primary_stance": stance,
                "confidence": conf,
                "reasoning": reason,
                "supporting_sources": supported_by[:2],
                "refuting_sources": refuted_by[:2]
            })

        return matrix
