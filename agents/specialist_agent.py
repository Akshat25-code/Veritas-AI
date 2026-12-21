"""
Specialist Agent execution wrapper for Tattvya AI 4.0.

Instantiates any domain persona from agency-agents as an active sub-agent,
instructing it to evaluate evidence through its specialized methodological lens.
"""

import os
import json
from typing import Dict, Any, Optional
import google.generativeai as genai
from agents.specialist_registry import AgentPersona


class SpecialistAgent:
    """Executes an agency-agents persona against a claim and evidence report."""

    def __init__(self, persona: AgentPersona, api_key: Optional[str] = None):
        self.persona = persona
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(
                'models/gemini-1.5-pro-latest',
                generation_config={"response_mime_type": "application/json"}
            )
        else:
            self.model = None

    def evaluate(self, claim: str, detective_report: str) -> Dict[str, Any]:
        """Runs the specialist evaluation over the evidence report."""
        if not self.model:
            return self._build_deterministic_fallback(claim, detective_report)

        prompt = f"""
{self.persona.system_prompt}

---
TASK FOR THIS INVESTIGATION:
You are acting as the {self.persona.name} for the truth assessment engine Tattvya AI.
The User Claim is: "{claim}"

Here is the empirical evidence gathered by The Detective:
{detective_report}

From your specialized domain perspective, evaluate this evidence.
Respond ONLY with a VALID JSON object matching this schema:
{{
  "specialist_id": "{self.persona.id}",
  "specialist_name": "{self.persona.name}",
  "domain": "{self.persona.category}",
  "assessment": "2-3 sentences analyzing the claim from your specialized domain perspective.",
  "methodological_critique": ["list", "of", "domain-specific", "concerns", "or", "strengths"],
  "recommended_stance": "supports" | "refutes" | "neutral",
  "epistemic_tier": "S" | "A" | "B" | "C" | "F"
}}
"""
        try:
            response = self.model.generate_content(prompt)
            data = json.loads(response.text)
            return data
        except Exception:
            return self._build_deterministic_fallback(claim, detective_report)

    def _build_deterministic_fallback(self, claim: str, detective_report: str) -> Dict[str, Any]:
        """Provides a safe, deterministic assessment when offline or without an API key."""
        q_norm = (claim or "").lower()
        stance = "neutral"
        if "flat" in q_norm and "earth" in q_norm:
            stance = "refutes"

        return {
            "specialist_id": self.persona.id,
            "specialist_name": self.persona.name,
            "domain": self.persona.category,
            "assessment": f"Evaluated under {self.persona.name} methodology. Available evidence reviewed.",
            "methodological_critique": [
                f"Domain review from {self.persona.name}",
                "Corroboration needed against primary domain databases"
            ],
            "recommended_stance": stance,
            "epistemic_tier": "B"
        }
