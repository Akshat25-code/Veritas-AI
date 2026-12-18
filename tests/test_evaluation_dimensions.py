"""Evaluation-dimension test suite for Veritas.

Measures the three key fact-checking quality dimensions:
1. Factual accuracy - verdicts match known labels and respect source tiers.
2. Uncertainty handling - weak or conflicting evidence lowers confidence, and
   the Devil's Advocate flag triggers at most one re-judge.
3. Explanation quality - verdicts are structured, cited, and readable.

The suite runs offline and deterministically in CI.
"""

import json
import re
from pathlib import Path

import pytest
from jsonschema import validate

from agents.council_5agents import Mode2SeriousCouncilOrchestrator
from agents.judge import JudgeAgent
from agents.mode1_fast_chat import Mode1FastChatOrchestrator
from evaluation.runner import calculate_classification_metrics, score_to_label
from orchestrator import Orchestrator
from utils.evidential_math import calculate_evidential_scores

ROOT = Path(__file__).resolve().parents[1]


def _offline_judge() -> JudgeAgent:
    judge = JudgeAgent(api_key=None)
    judge.model = None
    judge.advocate_model = None
    return judge


def _report(source_name: str, url: str, snippet: str) -> str:
    return (
        "### Detective Report\n\n"
        f"#### Source 1: [{source_name}]({url})\n"
        f"**Snippet:** {snippet}\n"
    )


def _verdict(
    judge: JudgeAgent,
    claim: str,
    snippet: str,
    source: str = "Reference Source",
    url: str = "https://en.wikipedia.org/wiki/Main_Page",
) -> dict:
    raw = judge.run(claim, _report(source, url, snippet), "{}", "", "eval-test")
    return json.loads(raw)


# ---------------------------------------------------------------------------
# 1. Factual accuracy
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "claim,evidence,expected",
    [
        (
            "The Earth is flat and bordered by an ice wall.",
            "The flat Earth claim is a myth and is refuted by measurement evidence.",
            "REFUTES",
        ),
        (
            "Apollo 11 landed humans on the Moon in July 1969.",
            "NASA records confirm Apollo 11 landed humans on the Moon; evidence verified.",
            "SUPPORTS",
        ),
        (
            "Do vaccines cause autism?",
            "Studies show there is no link between vaccines and autism; no evidence.",
            "REFUTES",
        ),
        (
            "Water boils at 100C at sea level.",
            "Measurements show water boils at 100C at sea level; verified and observed.",
            "SUPPORTS",
        ),
    ],
    ids=["flat_earth_refuted", "apollo_supported", "vaccines_refuted", "water_boiling_supported"],
)
def test_factual_accuracy_on_known_claims(claim, evidence, expected):
    verdict = _verdict(_offline_judge(), claim, evidence)
    assert score_to_label(verdict["truth_score"]) == expected


def test_factual_accuracy_benchmark_threshold():
    items = [
        (
            "The Earth is flat and bordered by an ice wall.",
            "REFUTES",
            "This claim is false; evidence refutes it.",
        ),
        (
            "Apollo 11 landed humans on the Moon in July 1969.",
            "SUPPORTS",
            "NASA confirms the landing; evidence verified.",
        ),
        (
            "mRNA vaccines alter the recipient host genomic DNA sequence permanently.",
            "REFUTES",
            "Studies show mRNA vaccines do not alter genomic DNA; no evidence.",
        ),
        (
            "CRISPR-Cas9 can introduce double-stranded breaks at targeted genomic loci in eukaryotic cells.",
            "SUPPORTS",
            "Studies show CRISPR-Cas9 introduces targeted breaks; verified.",
        ),
        (
            "Arctic sea ice extent has exhibited a statistically significant downward trend over the satellite observation era.",
            "SUPPORTS",
            "Satellite measurements confirm the downward trend; observed evidence.",
        ),
        (
            "Global average surface temperature warming since 1950 is primarily driven by changes in solar irradiance rather than greenhouse gases.",
            "REFUTES",
            "Evidence refutes solar irradiance as the primary driver; this is false.",
        ),
    ]
    judge = _offline_judge()
    y_true = []
    y_pred = []
    for claim, gold, snippet in items:
        verdict = _verdict(judge, claim, snippet)
        y_true.append(gold)
        y_pred.append(score_to_label(verdict["truth_score"]))

    metrics = calculate_classification_metrics(y_true, y_pred)
    assert metrics["sample_count"] == len(items)
    assert metrics["accuracy"] >= 0.8
    assert metrics["macro_f1"] >= 0.75


def test_source_tier_weighting_changes_truth_score():
    strong_support = calculate_evidential_scores(
        [
            {"name": "Peer-reviewed study", "tier": "S", "stance": "supports"},
            {"name": "Social post", "tier": "F", "stance": "refutes"},
        ]
    )
    strong_refute = calculate_evidential_scores(
        [
            {"name": "Social post", "tier": "F", "stance": "supports"},
            {"name": "Peer-reviewed study", "tier": "S", "stance": "refutes"},
        ]
    )
    assert strong_support["truth_score"] > 50
    assert strong_refute["truth_score"] < 50
    assert strong_support["truth_score"] > strong_refute["truth_score"]


# ---------------------------------------------------------------------------
# 2. Uncertainty handling
# ---------------------------------------------------------------------------

def test_insufficient_evidence_is_reported_as_uncertain():
    scores = calculate_evidential_scores([])
    assert scores["truth_score"] == 50
    assert scores["verdict_classification"] == "INSUFFICIENT_EVIDENCE"
    assert scores["confidence_score"] <= 20
    assert scores["epistemic_uncertainty"] == 1.0


def test_conflicting_evidence_is_more_uncertain_than_agreement():
    unanimous = calculate_evidential_scores(
        [
            {"tier": "S", "stance": "supports"},
            {"tier": "S", "stance": "supports"},
        ]
    )
    conflicting = calculate_evidential_scores(
        [
            {"tier": "S", "stance": "supports"},
            {"tier": "S", "stance": "refutes"},
        ]
    )
    assert conflicting["epistemic_uncertainty"] > unanimous["epistemic_uncertainty"]
    assert conflicting["confidence_score"] < unanimous["confidence_score"]
    assert 40 <= conflicting["truth_score"] <= 60


def test_low_coverage_is_more_uncertain_than_well_covered():
    low_coverage = calculate_evidential_scores(
        [{"tier": "B", "stance": "supports"}]
    )
    high_coverage = calculate_evidential_scores(
        [
            {"tier": "S", "stance": "supports"},
            {"tier": "S", "stance": "supports"},
            {"tier": "A", "stance": "supports"},
        ]
    )
    assert low_coverage["epistemic_uncertainty"] > high_coverage["epistemic_uncertainty"]
    assert low_coverage["confidence_score"] <= high_coverage["confidence_score"]


def _run_orchestrator_with_advocate(monkeypatch, uncertainty_flag: bool):
    import memory.long_term as lt
    from agents.detective import DetectiveAgent
    from agents.judge import JudgeAgent as Judge
    from agents.skeptic import SkepticAgent
    from agents.specialist_router import GLOBAL_SPECIALIST_ROUTER

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(lt, "add_investigation", lambda *a, **k: None, raising=True)
    monkeypatch.setattr(lt, "find_similar", lambda *a, **k: [], raising=True)
    monkeypatch.setattr(
        GLOBAL_SPECIALIST_ROUTER,
        "select_specialists",
        lambda claim, max_agents=2: [],
        raising=True,
    )
    monkeypatch.setattr(
        DetectiveAgent,
        "run",
        lambda self, q: _report("NASA", "https://www.nasa.gov", "Evidence confirms the claim."),
        raising=True,
    )
    monkeypatch.setattr(
        SkepticAgent,
        "run",
        lambda self, r: json.dumps(
            {
                "summary": "ok",
                "biases": [],
                "fallacies": [],
                "missing_context": [],
                "source_reliability": [],
                "coverage_score": 1,
                "schema_version": "1.0",
            }
        ),
        raising=True,
    )

    judge_calls = []

    def fake_judge_run(
        self,
        query,
        detective_report,
        skeptic_critique,
        memory_context="",
        investigation_id="unknown",
        propositions=None,
        nli_matrix=None,
    ):
        judge_calls.append(skeptic_critique)
        return json.dumps(
            {
                "verdict": "The claim is supported.",
                "truth_score": 80,
                "bias_radar": {"political": 0, "emotional": 0, "corporate": 0},
                "confidence_score": 70,
                "sources_tier": [],
                "eli5": "Simple explanation.",
                "related_queries": ["a", "b", "c"],
                "schema_version": "1.0",
                "investigation_id": investigation_id,
                "errors": [],
            }
        )

    monkeypatch.setattr(Judge, "run", fake_judge_run, raising=True)
    monkeypatch.setattr(
        Judge,
        "play_devils_advocate",
        lambda self, q, v: {
            "counter_argument": "Alternative explanation.",
            "uncertainty_flag": uncertainty_flag,
            "reason": "test",
        },
        raising=True,
    )

    out = Orchestrator().run(
        "Apollo 11 landed humans on the Moon in July 1969.",
        api_key=None,
        stage_timeout=5,
    )
    return out, judge_calls


def test_uncertainty_flag_triggers_one_bounded_rejudge(monkeypatch):
    out, judge_calls = _run_orchestrator_with_advocate(monkeypatch, True)
    assert out["advocate"]["uncertainty_flag"] is True
    assert len(judge_calls) == 2
    assert "Alternative explanation." not in judge_calls[0]
    assert "Alternative explanation." in judge_calls[1]
    assert out["verdict"]["truth_score"] == 80


def test_no_uncertainty_flag_skips_rejudge(monkeypatch):
    out, judge_calls = _run_orchestrator_with_advocate(monkeypatch, False)
    assert out["advocate"]["uncertainty_flag"] is False
    assert len(judge_calls) == 1


# ---------------------------------------------------------------------------
# 3. Explanation quality
# ---------------------------------------------------------------------------

def _explanation_quality_score(verdict: dict) -> float:
    verdict_text = str(verdict.get("verdict", ""))
    checks = [
        bool(verdict_text.strip()),
        bool(str(verdict.get("eli5", "")).strip()),
        bool(verdict.get("sources_tier")),
        all(k in (verdict.get("bias_radar") or {}) for k in ("political", "emotional", "corporate")),
        len(verdict.get("related_queries", [])) == 3,
        bool(re.search(r"\[[12]\]", verdict_text)),
        any(
            word in verdict_text.lower()
            for word in ("true", "false", "inconclusive", "void")
        ),
    ]
    return sum(checks) / len(checks)


def test_verdict_explanation_is_structured_cited_and_schema_valid():
    schema_path = ROOT / "schemas" / "verdict_schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    verdict = _verdict(
        _offline_judge(),
        "The Earth is flat and bordered by an ice wall.",
        "The flat Earth model is a myth and is refuted by evidence.",
        source="NASA Earth Science",
        url="https://www.nasa.gov/earth",
    )

    validate(instance=verdict, schema=schema)
    assert _explanation_quality_score(verdict) == 1.0
    assert verdict["sources_tier"]
    for source in verdict["sources_tier"]:
        assert source["name"] and source["reason"]
        assert source["tier"] in {"S", "A", "B", "C", "F"}
    assert "false" in verdict["verdict"].lower()


def test_mode1_fast_chat_always_cites_sources_and_explains_audit():
    orch = Mode1FastChatOrchestrator(
        provider="openai", api_key="mock_offline_key", model="gpt-4o"
    )
    result = orch.process("Tell me about Gita 2.47")

    assert result["audit"]["overall_status"] == "VERIFIED_ACCURATE"
    assert "[Source 1" in result["response"]
    assert result["sources"]
    source = result["sources"][0]
    for field in ("title", "reference", "translation", "url", "tier"):
        assert source.get(field)
    escalation = result["escalation_package"]
    assert escalation["claim"] == "Tell me about Gita 2.47"
    assert escalation["findings"]


def test_mode1_refutation_explains_correction():
    orch = Mode1FastChatOrchestrator(
        provider="openai", api_key="mock_offline_key", model="gpt-4o"
    )
    result = orch.process("Gita 2.47 says you must get guaranteed results for your action")

    assert result["audit"]["overall_status"] == "REFUTED"
    finding = result["audit"]["findings"][0]
    assert finding["status"] == "CONTRADICTED"
    assert finding["correction"]
    assert "[Source 1" in result["response"]


def test_mode2_council_produces_auditable_dossier_explanation():
    orch = Mode2SeriousCouncilOrchestrator(
        provider="openai", api_key="mock_offline_key", model="gpt-4o"
    )
    report = orch.run_investigation("Bhagavad Gita 2.47 on selfless action")

    assert report["mode"] == "SERIOUS_MODE_5_AGENTS"
    assert report["summary"].strip()
    assert "%" in report["summary"]
    assert len(report["consensus_matrix"]) == 4
    for row in report["consensus_matrix"]:
        assert row["agent"] and row["role"] and row["stance"] and row["confidence"]
    assert report["primary_sources"]
    first_source = report["primary_sources"][0]
    for field in ("work", "reference", "tier", "url"):
        assert first_source.get(field)
    assert report["myth_debunking"].get("debunking_notes")
    assert report["historical_context"].get("context_summary")
    assert report["linguistic_audit"].get("root_etymology")
