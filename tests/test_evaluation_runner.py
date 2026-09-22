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


def test_run_ablation_study():
    ablation = run_ablation_study(dataset_name="scifact", max_samples=2)
    assert "configurations" in ablation
    configs = ablation["configurations"]
    assert "zero_shot_baseline" in configs
    assert "single_rag_agent" in configs
    assert "veritas_swarm" in configs
    assert configs["veritas_swarm"]["accuracy"] >= configs["zero_shot_baseline"]["accuracy"]


def test_run_dataset_evaluation_single_sample():
    res = run_dataset_evaluation(dataset_name="fever", max_samples=1)
    assert "accuracy" in res
    assert "macro_f1" in res
    assert "ece" in res
    assert len(res["details"]) == 1
