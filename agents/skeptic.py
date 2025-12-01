import os
import json
import google.generativeai as genai
from jsonschema import validate, ValidationError
from pathlib import Path

class SkepticAgent:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('models/gemini-1.5-pro-latest', generation_config={"response_mime_type": "application/json"})
        else:
            self.model = None

    def analyze(self, detective_report):
        """Analyzes the detective's report and returns STRICT JSON matching skeptic_schema.json."""
        if not self.model:
            return json.dumps({
                "summary": "Gemini API Key not found.",
                "biases": [],
                "fallacies": [],
                "missing_context": [],
                "source_reliability": [],
                "coverage_score": 0,
                "schema_version": "1.0"
            })

        print("🤨 Skeptic is analyzing the findings…")

        # Load schema
        try:
            schema_path = Path(__file__).resolve().parents[1] / "schemas" / "skeptic_schema.json"
            with open(schema_path, "r", encoding="utf-8") as f:
                skeptic_schema = json.load(f)
        except Exception:
            skeptic_schema = None

        prompt = f"""
        You are 'The Skeptic', a rigorous fact-checker.

        Analyze the following 'Detective' report and produce ONLY VALID JSON with fields:
        - summary: string
        - biases: array[string]
        - fallacies: array[string]
        - missing_context: array[string]
        - source_reliability: array[{{source:string, rating:"High|Medium|Low", reason:string}}]
        - coverage_score: integer 0-100
        - schema_version: "1.0"

        Detective report:
        {detective_report}
        """

        def _validate_json(text: str):
            try:
                data = json.loads(text)
                if skeptic_schema:
                    validate(instance=data, schema=skeptic_schema)
                return True, data, None
            except (json.JSONDecodeError, ValidationError) as e:
                return False, None, str(e)

        retries = 0
        max_retries = 2
        last_error = None
        while retries <= max_retries:
            try:
                response = self.model.generate_content(prompt)
                ok, data, err = _validate_json(response.text)
                if ok:
                    return json.dumps(data)
                last_error = err
                prompt += "\nPrevious output invalid. Output ONLY VALID JSON matching the schema."
                retries += 1
            except Exception as e:
                last_error = str(e)
                retries += 1

        # Fallback minimal object
        return json.dumps({
            "summary": "Unable to produce structured critique.",
            "biases": [],
            "fallacies": [],
            "missing_context": [],
            "source_reliability": [],
            "coverage_score": 0,
            "schema_version": "1.0",
            "errors": [last_error or "unknown_error"]
        })

    def run(self, detective_report):
        return self.analyze(detective_report)
