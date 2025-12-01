import json
from pathlib import Path
import types
import builtins

from agents.skeptic import SkepticAgent


class _SeqModel:
    """Fake model that returns invalid then valid JSON in .generate_content()."""
    def __init__(self, outputs):
        self._outputs = outputs
        self.calls = 0

    class _Resp:
        def __init__(self, text):
            self.text = text

    def generate_content(self, prompt):
        out = self._outputs[min(self.calls, len(self._outputs)-1)]
        self.calls += 1
        return _SeqModel._Resp(out)


def test_skeptic_returns_valid_json_after_retry(monkeypatch):
    # Load skeptic schema
    schema_path = Path(__file__).resolve().parents[1] / "schemas" / "skeptic_schema.json"
    assert schema_path.exists(), "skeptic_schema.json missing"

    invalid = "not json"
    valid = json.dumps({
        "summary": "Some sources show mixed quality.",
        "biases": ["confirmation bias"],
        "fallacies": ["ad hominem"],
        "missing_context": ["no time range"],
        "source_reliability": [{"source": "Example", "rating": "Medium", "reason": "unclear authorship"}],
        "coverage_score": 75,
        "schema_version": "1.0"
    })

    fake = _SeqModel([invalid, valid])

    # Monkeypatch SkepticAgent to use fake model regardless of API key
    def _init(self, api_key=None):
        self.api_key = "fake"
        self.model = fake
    monkeypatch.setattr(SkepticAgent, "__init__", _init)

    s = SkepticAgent(api_key=None)
    out = s.analyze("Detective report here...")
    data = json.loads(out)

    # Check required fields exist
    assert isinstance(data, dict)
    assert data.get("schema_version") == "1.0"
    for key in ["summary", "biases", "fallacies", "missing_context", "source_reliability", "coverage_score"]:
        assert key in data
