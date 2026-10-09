import pytest
from evaluation.runner import (
    score_to_label,
    calculate_classification_metrics,
    calculate_ece,
    run_benchmarks,
    run_ablation_study,
    run_dataset_evaluation
)


def test_score_to_label():
    assert score_to_label(90) == "SUPPORTS"
    assert score_to_label(65) == "SUPPORTS"
    assert score_to_label(15) == "REFUTES"
    assert score_to_label(35) == "REFUTES"
    assert score_to_label(50) == "NOT_ENOUGH_INFO"


def test_calculate_classification_metrics():
    y_true = ["SUPPORTS", "REFUTES", "NOT_ENOUGH_INFO", "SUPPORTS"]
    y_pred = ["SUPPORTS", "REFUTES", "NOT_ENOUGH_INFO", "SUPPORTS"]
    
    metrics = calculate_classification_metrics(y_true, y_pred)
    assert metrics["accuracy"] == 1.0
    assert metrics["macro_f1"] == 1.0

    y_pred_imperfect = ["SUPPORTS", "SUPPORTS", "NOT_ENOUGH_INFO", "REFUTES"]
    imperfect_metrics = calculate_classification_metrics(y_true, y_pred_imperfect)
    assert imperfect_metrics["accuracy"] == 0.5
    assert 0.0 < imperfect_metrics["macro_f1"] < 1.0


def test_calculate_ece():
    # Perfectly calibrated confidence: 100% confidence on all correct predictions
    confidences = [1.0, 1.0, 1.0]
    correct = [True, True, True]
    ece = calculate_ece(confidences, correct)
    assert ece == 0.0

    # Overconfident: 100% confidence on all incorrect predictions
    bad_correct = [False, False, False]
    bad_ece = calculate_ece(confidences, bad_correct)
    assert bad_ece == 1.0


def test_run_ablation_study(monkeypatch):
    import evaluation.runner as runner_mod
    from agents.detective import DetectiveAgent
    from utils.llm_gateway import UniversalLLMGateway
    monkeypatch.setattr(
        runner_mod.Orchestrator, "run",
        lambda self, claim, stage_timeout=10.0, api_key=None: {
            "verdict": {"truth_score": 85, "confidence_score": 75},
            "verdict_json": '{"truth_score": 85}',
        },
        raising=True,
    )
    monkeypatch.setattr(
        DetectiveAgent, "search",
        lambda self, q, max_results=1: [{"title": "Evidence confirms finding", "body": "Studies show evidence confirmed and verified."}],
        raising=True,
    )
    monkeypatch.setattr(
        UniversalLLMGateway, "generate",
        lambda self, prompt, temperature=0.0, system_instruction=None, json_mode=False: '{"score": 80}',
        raising=True,
    )
    ablation = run_ablation_study(dataset_name="scifact", max_samples=2)
    assert "configurations" in ablation
    configs = ablation["configurations"]
    assert "zero_shot_baseline" in configs
    assert "single_rag_agent" in configs
    assert "veritas_swarm" in configs
    # Measured live: each config must report valid metrics (ranking varies offline vs API key)
    for cfg in configs.values():
        assert 0.0 <= cfg["accuracy"] <= 1.0
        assert 0.0 <= cfg["macro_f1"] <= 1.0
        assert 0.0 <= cfg["ece"] <= 1.0


def test_run_dataset_evaluation_single_sample(monkeypatch):
    import evaluation.runner as runner_mod
    monkeypatch.setattr(
        runner_mod.Orchestrator, "run",
        lambda self, claim, stage_timeout=10.0, api_key=None: {
            "verdict": {"truth_score": 90, "confidence_score": 80},
            "verdict_json": '{"truth_score": 90}',
        },
        raising=True,
    )
    res = run_dataset_evaluation(dataset_name="fever", max_samples=1)
    assert "accuracy" in res
    assert "macro_f1" in res
    assert "ece" in res
    assert len(res["details"]) == 1
