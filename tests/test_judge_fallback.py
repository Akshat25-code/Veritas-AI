import json
from agents.judge import JudgeAgent

FAKE_DETECTIVE = """
### 🕵️ Detective's Deep Search Report

**Search Query:** Is the Earth flat?

#### Source 1: [NASA - Earth facts](https://www.nasa.gov/earth-facts)
**Snippet:** NASA imagery and physics confirm the Earth is an oblate spheroid.

#### Source 2: [Wikipedia - Shape of the Earth](https://en.wikipedia.org/wiki/Figure_of_the_Earth)
**Snippet:** The figure of the Earth is well approximated by an oblate spheroid.
"""


def test_judge_fallback_generates_evidence_without_api_key():
    j = JudgeAgent(api_key=None, investigation_id="test")
    out = j.synthesize(
        query="Is the Earth flat?",
        detective_report=FAKE_DETECTIVE,
        skeptic_critique="{}",
        memory_context="",
        investigation_id="test",
    )
    data = json.loads(out) if isinstance(out, str) else out
    assert isinstance(data, dict)
    assert "verdict" in data
    assert "Final verdict:" in data["verdict"]
    assert isinstance(data.get("evidence", []), list)
    # Expect a strong refutation with low truth score
    assert data.get("truth_score", 50) <= 10
    # Evidence items should map to provided sources
    names = [e.get("name", "") for e in data.get("evidence", [])]
    assert any("NASA" in n or "Nasa" in n for n in names)
    assert any("Wikipedia" in n for n in names)
