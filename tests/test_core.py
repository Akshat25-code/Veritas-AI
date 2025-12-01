import pytest
from agents.detective import DetectiveAgent
from agents.skeptic import SkepticAgent
from agents.judge import JudgeAgent
import os

# Mock Data for offline testing
MOCK_REPORT = "### Detective Report\nSource: Wikipedia\nContent: AI is a field of computer science."
MOCK_CRITIQUE = "The report is generally accurate but lacks specific examples."

def test_detective_initialization():
    agent = DetectiveAgent()
    assert agent.ddgs is not None

def test_detective_fallback():
    """Test that detective returns fallback data instead of crashing on bad query"""
    agent = DetectiveAgent()
    # Force a crash-inducing query or mock the internal search to fail
    # For now, we test the fallback structure by calling it directly
    fallback = agent.get_fallback_data("xyz")
    assert len(fallback) > 0
    assert "fallback" in fallback[0]['body']

def test_skeptic_initialization():
    # We allow initialization without key, but it should handle it gracefully
    agent = SkepticAgent(api_key="test_key")
    assert agent.model is not None

def test_judge_initialization():
    agent = JudgeAgent(api_key="test_key")
    assert agent.model is not None

def test_memory_module():
    from utils.memory import Memory
    mem = Memory()
    mem.add_interaction("Q1", "A1")
    assert len(mem.history) == 1
    assert mem.history[0]['query'] == "Q1"

if __name__ == "__main__":
    print("Run 'pytest tests/' to execute tests.")

def test_verdict_schema_validation():
    """Ensure our verdict schema accepts a minimal valid object."""
    from jsonschema import validate
    import json
    from pathlib import Path

    schema_path = Path(__file__).resolve().parents[1] / "schemas" / "verdict_schema.json"
    with open(schema_path, "r", encoding="utf-8") as f:
        schema = json.load(f)

    sample = {
        "verdict": "Sample verdict",
        "truth_score": 50,
        "bias_radar": {"political": 0, "emotional": 0, "corporate": 0},
        "confidence_score": 50,
        "sources_tier": [{"name": "Wikipedia", "tier": "A", "reason": "General reference", "url": "https://wikipedia.org"}],
        "eli5": "A simple explanation",
        "related_queries": ["What sources support this?", "Any counterpoints?", "Further reading?"],
        "schema_version": "1.0",
        "investigation_id": "test-id"
    }

    # Should not raise
    validate(instance=sample, schema=schema)
