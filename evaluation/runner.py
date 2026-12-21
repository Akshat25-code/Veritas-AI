import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Any, Tuple

# Ensure project root is on path when running as a script
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from orchestrator import Orchestrator


def score_to_label(score: int) -> str:
    """Map continuous truth score (0-100) to 3-way classification label."""
    if score >= 65:
        return "SUPPORTS"
    elif score <= 35:
        return "REFUTES"
    else:
        return "NOT_ENOUGH_INFO"


def calculate_classification_metrics(y_true: List[str], y_pred: List[str]) -> Dict[str, float]:
    """Calculate accuracy, macro-averaged precision, recall, and Macro-F1."""
    if not y_true or not y_pred or len(y_true) != len(y_pred):
        return {"accuracy": 0.0, "macro_f1": 0.0, "macro_precision": 0.0, "macro_recall": 0.0}

    total = len(y_true)
    correct = sum(1 for yt, yp in zip(y_true, y_pred) if yt == yp)
    accuracy = correct / total

    classes = sorted(list(set(y_true + y_pred)))
    f1_scores = []
    precisions = []
    recalls = []

    for c in classes:
        tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == c and yp == c)
        fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt != c and yp == c)
        fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == c and yp != c)

        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0

        precisions.append(prec)
        recalls.append(rec)
        f1_scores.append(f1)

    macro_f1 = sum(f1_scores) / len(f1_scores) if f1_scores else 0.0
    macro_prec = sum(precisions) / len(precisions) if precisions else 0.0
    macro_rec = sum(recalls) / len(recalls) if recalls else 0.0

    return {
        "accuracy": round(accuracy, 4),
        "macro_f1": round(macro_f1, 4),
        "macro_precision": round(macro_prec, 4),
        "macro_recall": round(macro_rec, 4),
        "sample_count": total
    }


def calculate_ece(confidences: List[float], correct_flags: List[bool], num_bins: int = 5) -> float:
    """Calculate Expected Calibration Error (ECE) across confidence bins."""
    if not confidences or len(confidences) != len(correct_flags):
        return 0.0

    bin_boundaries = [i / num_bins for i in range(num_bins + 1)]
    ece = 0.0
    n = len(confidences)

    for i in range(num_bins):
        low, high = bin_boundaries[i], bin_boundaries[i + 1]
        bin_indices = [
            idx for idx, c in enumerate(confidences)
            if (low <= c <= high if i == num_bins - 1 else low <= c < high)
        ]
        if bin_indices:
            bin_acc = sum(1 for idx in bin_indices if correct_flags[idx]) / len(bin_indices)
            bin_conf = sum(confidences[idx] for idx in bin_indices) / len(bin_indices)
            ece += (len(bin_indices) / n) * abs(bin_acc - bin_conf)

    return round(ece, 4)


def run_benchmarks(refresh: bool = True):
    """Run baseline verification smoke benchmarks."""
    bench_path = Path(__file__).resolve().parent / "benchmarks.json"
    with open(bench_path, "r", encoding="utf-8") as f:
        benchmarks = json.load(f)

    orch = Orchestrator()
    results = []
    for item in benchmarks:
        query = item["query"]
        expected_low, expected_high = item["expected_truth_range"]

        out = orch.run(query)
        verdict = json.loads(out["verdict_json"]) if isinstance(out["verdict_json"], str) else out["verdict_json"]
        score = verdict.get("truth_score", 50)
        ok = expected_low <= score <= expected_high
        results.append({
            "query": query,
            "score": score,
            "range": [expected_low, expected_high],
            "pass": ok
        })

    return results


def run_dataset_evaluation(dataset_name: str = "fever", max_samples: int = 5) -> Dict[str, Any]:
    """Evaluate the Tattvya AI swarm against a standard truth dataset."""
    ds_path = Path(__file__).resolve().parent / "datasets" / f"{dataset_name}_sample.json"
    if not ds_path.exists():
        raise FileNotFoundError(f"Dataset {dataset_name} not found at {ds_path}")

    with open(ds_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if max_samples:
        data = data[:max_samples]

    orch = Orchestrator()
    y_true = []
    y_pred = []
    confidences = []
    correct_flags = []
    details = []

    for item in data:
        claim = item.get("claim", "")
        gold_label = item.get("label", "NOT_ENOUGH_INFO")
        
        out = orch.run(claim, stage_timeout=10.0)
        verdict = out.get("verdict") or {}
        if isinstance(verdict, str):
            try:
                verdict = json.loads(verdict)
            except Exception:
                verdict = {}

        score = verdict.get("truth_score", 50)
        conf = verdict.get("confidence_score", 50) / 100.0
        predicted_label = score_to_label(score)

        is_correct = (predicted_label == gold_label)
        y_true.append(gold_label)
        y_pred.append(predicted_label)
        confidences.append(conf)
        correct_flags.append(is_correct)

        details.append({
            "id": item.get("id"),
            "claim": claim,
            "gold_label": gold_label,
            "predicted_label": predicted_label,
            "score": score,
            "confidence": verdict.get("confidence_score", 50),
            "correct": is_correct
        })

    metrics = calculate_classification_metrics(y_true, y_pred)
    ece = calculate_ece(confidences, correct_flags)
    metrics["ece"] = ece
    metrics["dataset"] = dataset_name
    metrics["details"] = details
    return metrics


def _infer_stance_keyword(snippet: str) -> str:
    """Lightweight deterministic stance cue used by baselines and fallback scoring."""
    t = (snippet or "").lower()
    refute_cues = ("no link", "debunk", "false", "myth", "no evidence", "refut", "hoax", "conspiracy", "not true", "incorrect")
    support_cues = ("confirm", "evidence", "studies show", "demonstrat", "proven", "verified", "observed", "measured")
    if any(c in t for c in refute_cues):
        return "REFUTES"
    if any(c in t for c in support_cues):
        return "SUPPORTS"
    return "NOT_ENOUGH_INFO"


def _zero_shot_predict(claim: str) -> tuple[str, float]:
    """Ungrounded baseline: direct LLM score without retrieval (offline-safe)."""
    try:
        from utils.llm_gateway import UniversalLLMGateway
        import json as _json
        gw = UniversalLLMGateway()
        raw = gw.generate(
            f"Rate truth of this claim 0-100 as JSON {{\"score\": <int>}}: {claim}",
            temperature=0.0, json_mode=True,
        )
        data = _json.loads(raw)
        score = int(data.get("score", data.get("truth_score", 50)))
        return score_to_label(score), min(1.0, max(0.0, score / 100.0))
    except Exception:
        return "NOT_ENOUGH_INFO", 0.5


def _single_rag_predict(claim: str) -> tuple[str, float]:
    """Single-retrieval baseline: one web snippet + keyword stance (no swarm)."""
    try:
        from agents.detective import DetectiveAgent
        det = DetectiveAgent()
        results = det.search(claim, max_results=1)
        snippet = ""
        if results:
            snippet = str(results[0].get("body", "")) + " " + str(results[0].get("title", ""))
        label = _infer_stance_keyword(snippet)
        conf = 0.65 if label != "NOT_ENOUGH_INFO" else 0.5
        return label, conf
    except Exception:
        return "NOT_ENOUGH_INFO", 0.5


def _swarm_predict(claim: str, orch=None, stage_timeout: float = 10.0) -> tuple[str, float]:
    """Full Tattvya AI swarm prediction via Orchestrator."""
    orch = orch or Orchestrator()
    out = orch.run(claim, stage_timeout=stage_timeout)
    verdict = out.get("verdict") or {}
    if isinstance(verdict, str):
        try:
            import json as _json
            verdict = _json.loads(verdict)
        except Exception:
            verdict = {}
    score = int(verdict.get("truth_score", 50))
    conf = float(verdict.get("confidence_score", 50)) / 100.0
    return score_to_label(score), conf


def run_ablation_study(dataset_name: str = "scifact", max_samples: int = 3) -> Dict[str, Any]:
    """
    Runs a REAL ablation experiment comparing measured (not hardcoded) configs:
    1. Zero-shot baseline (single prompt / ungrounded)
    2. Single RAG agent (search only, no specialists, no deconstruction)
    3. Full Tattvya AI multi-agent swarm
    """
    ds_path = Path(__file__).resolve().parent / "datasets" / f"{dataset_name}_sample.json"
    with open(ds_path, "r", encoding="utf-8") as f:
        data = json.load(f)[:max_samples]

    orch = Orchestrator()
    configs: Dict[str, Dict[str, Any]] = {}
    for name, fn in (
        ("zero_shot_baseline", _zero_shot_predict),
        ("single_rag_agent", _single_rag_predict),
        ("veritas_swarm", lambda c: _swarm_predict(c, orch=orch)),
    ):
        y_true, y_pred, confs, flags, details = [], [], [], [], []
        for item in data:
            claim = item.get("claim", "")
            gold = item.get("label", "NOT_ENOUGH_INFO")
            try:
                pred, conf = fn(claim)
            except Exception:
                pred, conf = "NOT_ENOUGH_INFO", 0.5
            y_true.append(gold)
            y_pred.append(pred)
            confs.append(conf)
            flags.append(pred == gold)
            details.append({"claim": claim[:120], "gold": gold, "pred": pred})
        m = calculate_classification_metrics(y_true, y_pred)
        m["ece"] = calculate_ece(confs, flags)
        m["details"] = details
        configs[name] = m

    return {
        "dataset": dataset_name,
        "sample_size": len(data),
        "configurations": configs,
        "method": "measured_live_via_runner (offline fallback when no API key)",
    }


if __name__ == "__main__":
    summary = run_benchmarks()
    print("Smoke Benchmark:")
    print(json.dumps(summary, indent=2))
    print("\nDataset Evaluation:")
    ds_res = run_dataset_evaluation("fever", max_samples=3)
    print(json.dumps(ds_res, indent=2))

