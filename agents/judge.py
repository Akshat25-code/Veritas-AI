import os
import json
import google.generativeai as genai
from jsonschema import validate, ValidationError
from pathlib import Path

from observability.logger import EventLogger

class JudgeAgent:
    def __init__(self, api_key=None, investigation_id: str = "unknown"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.logger = EventLogger({"agent": "judge", "investigation_id": investigation_id})
        if self.api_key:
            genai.configure(api_key=self.api_key)
            # Prefer latest, but keep fallbacks list for API versions
            self._model_candidates = [
                'models/gemini-1.5-pro-latest',
                'gemini-1.5-pro',
                'models/gemini-1.5-flash',
                'gemini-1.0-pro'
            ]
            # Initialize with the first; if it fails at runtime we switch
            self._current_model_name = self._model_candidates[0]
            self.model = genai.GenerativeModel(
                self._current_model_name,
                generation_config={"response_mime_type": "application/json"}
            )
            self.advocate_model = genai.GenerativeModel(self._current_model_name)  # schema enforced post-hoc
        else:
            self.model = None

        # Load verdict schema once
        try:
            schema_path = Path(__file__).resolve().parents[1] / "schemas" / "verdict_schema.json"
            with open(schema_path, "r", encoding="utf-8") as f:
                self.verdict_schema = json.load(f)
        except Exception:
            self.verdict_schema = None

        # Load optional source tier configuration
        # Format: {"domain": {"tier": "S|A|B|C|F", "reason": "..."}, ...}
        self.source_tier_map = {}
        try:
            cfg_path = Path(__file__).resolve().parents[1] / "config" / "source_tiers.json"
            if cfg_path.exists():
                with open(cfg_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        self.source_tier_map = data
        except Exception as e:
            # Non-fatal; fall back to built-in heuristics
            self.logger.log("warning", "judge.source_tier_config_load_failed", error=str(e))

    def _extract_domain(self, url: str) -> str:
        try:
            import re
            domain = re.sub(r"^https?://(www\.)?", "", url or "").split("/")[0]
            return domain
        except Exception:
            return ""

    def _tier_for_domain(self, url: str):
        """Return (tier, reason) for a URL using config if available, else heuristics."""
        domain = self._extract_domain(url)
        # Config-based lookup (exact or suffix match)
        if domain:
            # Exact
            cfg = self.source_tier_map.get(domain)
            if isinstance(cfg, dict) and cfg.get("tier"):
                return cfg.get("tier"), cfg.get("reason", f"Configured domain: {domain}")
            # Suffix match (e.g., *.mit.edu)
            for d, cfg in self.source_tier_map.items():
                try:
                    if domain.endswith(d) and isinstance(cfg, dict) and cfg.get("tier"):
                        return cfg.get("tier"), cfg.get("reason", f"Configured domain suffix: {d}")
                except Exception:
                    continue

        # Built-in simple heuristics
        s_tier = ["nasa.gov", "nih.gov", "who.int", "nature.com", "science.org"]
        a_tier = ["britannica.com", "wikipedia.org", "stanford.edu", "mit.edu", "harvard.edu", "ox.ac.uk"]
        if any(d in domain for d in s_tier):
            return "S", f"Trusted scientific/official domain: {domain}"
        if any(d in domain for d in a_tier):
            return "A", f"Generally reliable reference domain: {domain}"
        return "B", f"Unclassified domain: {domain}"

    def synthesize(self, query, detective_report, skeptic_critique, memory_context: str = "", investigation_id: str = "unknown"):
        # If model is unavailable, we'll skip generation and build a heuristic fallback below
        model_available = self.model is not None

        self.logger.log("info", "judge.start", message="Judge is deliberating...")
        
        prompt = f"""
        You are 'The Judge', an impartial arbiter of truth.
        
        The User asked: "{query}"
        
        'The Detective' found these facts:
        {detective_report}
        
        'The Skeptic' raised these concerns:
        {skeptic_critique}

        Prior session context:
        {memory_context}
        
        Your Task:
        Analyze the evidence and provide a structured JSON response with the following fields:
        
        1. "verdict": A clear, direct answer in Markdown WITH inline numeric citations like [1], [2] that refer to the sources you list.
           - Include a short reasoning paragraph and then a final sentence beginning with "Final verdict:".
        2. "truth_score": An integer from 0 to 100 (0 = False, 100 = True).
        3. "bias_radar": {{
            "political": integer (-100 to 100, where -100=Left, 0=Center, 100=Right),
            "emotional": integer (0 to 100, where 0=Neutral, 100=Highly Emotional/Sensational),
            "corporate": integer (0 to 100, where 0=None, 100=High Corporate Bias)
        }}
        4. "confidence_score": integer (0-100).
        5. "sources_tier": List of objects {{ "name": "Source Name", "tier": "S/A/B/C/F", "reason": "Why", "url": "https://..." }}
           - Include at least 2 sources if available. Order them to match your [1], [2] citations.
          6. "evidence": an array of objects summarizing what each source says, with the fields:
              - name, url, summary (1-3 sentences), stance ("supports"|"refutes"|"neutral")
              - Include at least 2 sources if available. Order them to match your [1], [2] citations.
          7. "eli5": A simple explanation for a 5-year-old.
          8. "related_queries": List of 3 follow-up questions the user might want to ask.
          9. "schema_version": "1.0"
          10. "investigation_id": "{investigation_id}"
        
        Only output VALID JSON. Do not include backticks. Do not include any text outside the JSON.
        """
        
        def _validate_json(text: str):
            try:
                data = json.loads(text)
                if self.verdict_schema:
                    validate(instance=data, schema=self.verdict_schema)
                return True, data, None
            except (json.JSONDecodeError, ValidationError) as e:
                return False, None, str(e)

        # Primary attempt + up to 2 corrective retries
        retries = 0
        max_retries = 2
        last_error = None
        if model_available:
            while retries <= max_retries:
                try:
                    with self.logger.timed("judge.generate"):
                        response = self.model.generate_content(prompt)
                    valid, data, err = _validate_json(response.text)
                    if valid:
                        self.logger.log("info", "judge.valid_json", retries=retries)
                        return response.text
                    else:
                        self.logger.log("warning", "judge.invalid_json", retries=retries, error=err)
                        last_error = err
                        # corrective prompt
                        prompt = (
                            prompt
                            + "\n\nPrevious output was invalid JSON or did not match schema. Please strictly output VALID JSON matching the schema with required fields."
                        )
                        retries += 1
                except Exception as e:
                    err_str = str(e)
                    self.logger.log("error", "judge.error", error=err_str)
                    # If model not found/unsupported, rotate to next candidate
                    if any(tok in err_str for tok in ["404", "not found", "not supported"]):
                        try:
                            idx = self._model_candidates.index(self._current_model_name)
                            if idx + 1 < len(self._model_candidates):
                                self._current_model_name = self._model_candidates[idx + 1]
                                self.logger.log("warning", "judge.model.rotate", new_model=self._current_model_name)
                                self.model = genai.GenerativeModel(self._current_model_name, generation_config={"response_mime_type": "application/json"})
                                self.advocate_model = genai.GenerativeModel(self._current_model_name)
                                # retry without incrementing retries to give the new model a chance
                                continue
                        except Exception:
                            pass
                    last_error = str(e)
                    retries += 1
        else:
            last_error = "no_api_key"

        # Fallback: derive a reasoned verdict from Detective's report (no LLM)
        import re
        def _extract_sources(markdown: str):
            pattern = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
            sources = []
            for m in pattern.finditer(markdown):
                name, url = m.group(1), m.group(2)
                sources.append({"name": name, "url": url})
            return sources[:5]

        def _extract_snippets(md: str):
            # Finds lines like "**Snippet:** ..." and returns in order
            snippets = []
            for line in md.splitlines():
                if line.strip().lower().startswith("**snippet:**"):
                    snippets.append(line.split("**Snippet:**",1)[-1].strip())
            return snippets

        srcs = _extract_sources(detective_report or "")
        sources_tier = []
        for s in srcs:
            tier, reason = self._tier_for_domain(s.get("url", ""))
            sources_tier.append({"name": s.get("name", "Unknown"), "tier": tier, "reason": reason, "url": s.get("url", "")})

        # Build evidence summaries from detective snippets
        evidence = []
        snippets = _extract_snippets(detective_report or "")
        for idx, s in enumerate(srcs[:3]):
            txt = snippets[idx] if idx < len(snippets) else "Summary unavailable from snippet."
            evidence.append({
                "name": s.get("name","Unknown"),
                "url": s.get("url",""),
                "summary": txt[:400],
                "stance": "neutral"
            })

        # Very light heuristic for some canonical claims
        q_norm = (query or "").lower()
        if "earth" in q_norm and ("flat" in q_norm or "flat?" in q_norm):
            truth_score = 2
            confidence = 90
            verdict_md = (
                f"The Earth is not flat. Multiple authoritative sources explain the Earth's oblate spheroid shape and the evidence from spaceflight, satellite imagery, and physics [1][2].\n\n"
                f"Final verdict: The claim 'The Earth is flat' is False."
            )
        else:
            # Fall back to cautious middle if we can't infer polarity
            truth_score = 60 if sources_tier else 50
            confidence = 50 if sources_tier else 30
            verdict_md = (
                "Based on the available sources and without model synthesis, there is partial evidence but insufficient certainty for a definitive call.\n\n"
                "Final verdict: Inconclusive without further analysis."
            )
        # Set stance for canonical refutation
        if "earth" in q_norm and ("flat" in q_norm or "flat?" in q_norm):
            for e in evidence:
                e["stance"] = "refutes"

        fallback = {
            "verdict": verdict_md,
            "truth_score": truth_score,
            "bias_radar": {"political": 0, "emotional": 0, "corporate": 0},
            "confidence_score": confidence,
            "sources_tier": sources_tier,
            "evidence": evidence,
            "eli5": "We used the links we had to make a simple decision without the big brain.",
            "related_queries": ["Show direct measurements", "What do satellites prove?", "How do horizons work?"],
            "schema_version": "1.0",
            "investigation_id": investigation_id,
            "errors": [last_error or "llm_unavailable_or_invalid_json"]
        }
        self.logger.log("warning", "judge.fallback_verdict")
        return json.dumps(fallback)

    def play_devils_advocate(self, query, original_verdict):
        """
        Argues against the original verdict.
        """
        if not self.model:
            return "Error: API Key missing."
            
        prompt = f"""
        You are 'The Devil's Advocate'.
        
        The User asked: "{query}"
        The Judge ruled: "{original_verdict}"
        
        Your Task:
        Construct a compelling argument AGAINST the Judge's ruling. 
        Find the 1% possibility that the Judge is wrong.
        Highlight the "Unknown Unknowns".
        
        Start with: "😈 **Wait a minute... let's look at the other side.**"
        """
        
        # We'll ask the model to return a small JSON object with counter_argument and uncertainty_flag
        adv_prompt = prompt + "\n\nRespond ONLY with valid JSON: {\"counter_argument\": <string>, \"uncertainty_flag\": <true|false>, \"reason\": <string>}"

        # Load schema
        import json
        from jsonschema import validate, ValidationError
        from pathlib import Path
        try:
            schema_path = Path(__file__).resolve().parents[1] / "schemas" / "advocate_schema.json"
            with open(schema_path, "r", encoding="utf-8") as f:
                advocate_schema = json.load(f)
        except Exception:
            advocate_schema = None

        def _parse_and_validate(text: str):
            try:
                start = text.find('{')
                data = json.loads(text[start:] if start != -1 else text)
                if advocate_schema:
                    validate(instance=data, schema=advocate_schema)
                return True, data, None
            except (json.JSONDecodeError, ValidationError) as e:
                return False, None, str(e)

        retries = 0
        max_retries = 2
        last_error = None
        while retries <= max_retries:
            try:
                with self.logger.timed("judge.advocate"):
                    response = self.advocate_model.generate_content(adv_prompt)
                ok, data, err = _parse_and_validate(response.text)
                if ok:
                    return data
                last_error = err
                self.logger.log("warning", "advocate.invalid_json", retries=retries, error=err)
                adv_prompt += "\nPrevious output invalid. Output ONLY VALID JSON matching the schema."
                retries += 1
            except Exception as e:
                self.logger.log("error", "judge.advocate_error", error=str(e))
                last_error = str(e)
                retries += 1
        return {"counter_argument": "Unable to generate structured counter-argument.", "uncertainty_flag": False, "reason": last_error or "unknown"}

    def run(self, query, detective_report, skeptic_critique, memory_context: str = "", investigation_id: str = "unknown"):
        return self.synthesize(query, detective_report, skeptic_critique, memory_context, investigation_id)
