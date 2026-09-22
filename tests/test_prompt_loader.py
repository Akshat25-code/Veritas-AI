import pytest
from utils.prompt_loader import load_prompt, reload_prompts


def test_load_existing_prompt():
    prompt = load_prompt("skeptic_critique", detective_report="Evidence details here.")
    assert "You are 'The Skeptic'" in prompt
    assert "Evidence details here." in prompt


def test_load_prompt_with_extension():
    prompt = load_prompt("skeptic_critique.md", detective_report="Report content.")
    assert "You are 'The Skeptic'" in prompt
    assert "Report content." in prompt


def test_load_prompt_missing_file():
    with pytest.raises(FileNotFoundError):
        load_prompt("non_existent_prompt_template_xyz")


def test_load_judge_synthesis_prompt():
    prompt = load_prompt(
        "judge_synthesis",
        query="Is water wet?",
        detective_report="Water facts",
        skeptic_critique="No bias",
        memory_context="Prior chat",
        calculated_metrics_context="Metrics: 95",
        investigation_id="test-123"
    )
    assert "You are 'The Judge'" in prompt
    assert "Is water wet?" in prompt
    assert "test-123" in prompt


def test_load_devils_advocate_prompt():
    prompt = load_prompt(
        "devils_advocate",
        query="Is water wet?",
        original_verdict="Water is wet."
    )
    assert "You are 'The Devil's Advocate'" in prompt
    assert "Water is wet." in prompt


def test_reload_prompts():
    p1 = load_prompt("skeptic_critique", detective_report="A")
    reload_prompts()
    p2 = load_prompt("skeptic_critique", detective_report="B")
    assert "A" in p1
    assert "B" in p2
