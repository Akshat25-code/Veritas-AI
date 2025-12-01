import json
from agents.judge import JudgeAgent


def test_source_tiers_config_applied_no_llm():
    # No API key triggers fallback path using config/heuristics
    j = JudgeAgent(api_key=None, investigation_id="tiers")
    detective_report = (
        "Found sources including: "
        "[NASA](https://www.nasa.gov/article) and "
        "[Wikipedia](https://en.wikipedia.org/wiki/Test) and "
        "[Unknown](https://news.unknown-source.example/article)"
    )
    out = j.synthesize(
        query="Is the Moon made of cheese?",
        detective_report=detective_report,
        skeptic_critique="{}",
        memory_context="",
        investigation_id="tiers",
    )
    data = json.loads(out)
    tiers = {item["name"]: item["tier"] for item in data.get("sources_tier", [])}
    # NASA should be S per config
    assert tiers.get("NASA") == "S"
    # Wikipedia should be A per config
    assert tiers.get("Wikipedia") == "A"
    # Unknown domain defaults to B (heuristic)
    assert tiers.get("Unknown") in {"B", "C", "F"}
