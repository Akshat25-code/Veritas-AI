import json
import types
import google.generativeai as genai

from agents.judge import JudgeAgent


class _RotatingFakeModel:
    """Fake model that errors on the first model name and succeeds on the second."""
    def __init__(self, model_name=None, generation_config=None):
        self.model_name = model_name

    class _Resp:
        def __init__(self, text):
            self.text = text

    def generate_content(self, prompt):
        # Fail on the first candidate, succeed on others
        if self.model_name in ("models/gemini-1.5-pro-latest",):
            raise Exception("404 models/gemini-1.5-pro-latest is not found for API version v1beta, or is not supported")
        # Return minimal valid verdict JSON
        text = json.dumps({
            "verdict": "Evidence indicates X [1].\n\nFinal verdict: True.",
            "truth_score": 80,
            "bias_radar": {"political": 0, "emotional": 10, "corporate": 0},
            "confidence_score": 70,
            "sources_tier": [],
            "eli5": "It looks true.",
            "related_queries": ["rq1", "rq2", "rq3"],
            "schema_version": "1.0",
            "investigation_id": "test"
        })
        return _RotatingFakeModel._Resp(text)


def test_judge_rotates_model_and_returns_json(monkeypatch):
    # Patch GenAI model class to rotating fake
    monkeypatch.setattr(genai, "GenerativeModel", _RotatingFakeModel)

    j = JudgeAgent(api_key="fake", investigation_id="test")
    out = j.synthesize(
        query="Is rotation working?",
        detective_report="[Source 1](https://example.com)",
        skeptic_critique="{}",
        memory_context="",
        investigation_id="test",
    )
    data = json.loads(out)
    # Validate minimal fields
    for key in ["verdict", "truth_score", "bias_radar", "confidence_score", "sources_tier", "eli5", "related_queries", "schema_version", "investigation_id"]:
        assert key in data
