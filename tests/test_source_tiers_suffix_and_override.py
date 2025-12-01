import json
import pytest

from agents.judge import JudgeAgent


def _run(j: JudgeAgent, sources_md: str):
    return json.loads(
        j.synthesize(
            query="tier check",
            detective_report=sources_md,
            skeptic_critique="{}",
            memory_context="",
            investigation_id="tier-test",
        )
    )


def test_suffix_match_subdomain_no_llm():
    j = JudgeAgent(api_key=None, investigation_id="tier-test")
    data = _run(j, "[MIT CSAIL](https://csail.mit.edu/news)")
    tiers = {t["name"]: t["tier"] for t in data.get("sources_tier", [])}
    assert tiers.get("MIT CSAIL") == "A"  # suffix match *.mit.edu → A


def test_config_override_precedence_no_llm():
    j = JudgeAgent(api_key=None, investigation_id="tier-test")
    # Override mapping for wikipedia.org to a custom lower tier to check precedence
    j.source_tier_map["wikipedia.org"] = {"tier": "C", "reason": "custom test override"}
    data = _run(j, "[Wikipedia](https://en.wikipedia.org/wiki/Test)")
    tiers = {t["name"]: t["tier"] for t in data.get("sources_tier", [])}
    assert tiers.get("Wikipedia") == "C"


def test_missing_config_falls_back_to_heuristics_no_llm():
    j = JudgeAgent(api_key=None, investigation_id="tier-test")
    # Remove config mapping to simulate missing/invalid config
    j.source_tier_map = {}
    data = _run(j, "[NASA](https://www.nasa.gov/article)")
    tiers = {t["name"]: t["tier"] for t in data.get("sources_tier", [])}
    # Heuristic should still classify NASA as S
    assert tiers.get("NASA") == "S"
