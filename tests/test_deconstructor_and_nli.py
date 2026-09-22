import pytest
from agents.deconstructor import ClaimDeconstructor
from agents.nli_classifier import NLIStanceClassifier
from agents.judge import JudgeAgent
from orchestrator import Orchestrator


def test_deconstructor_heuristic_compound_claim():
    deconstructor = ClaimDeconstructor(api_key=None)
    compound_claim = "The mRNA vaccine was developed in 2020 and it permanently alters human DNA."
    propositions = deconstructor.deconstruct(compound_claim)

    assert len(propositions) >= 2
    assert propositions[0]["id"] == "P1"
    assert "2020" in propositions[0]["statement"]
    assert propositions[1]["id"] == "P2"
    assert "alters" in propositions[1]["statement"]


def test_deconstructor_single_atomic_claim():
    deconstructor = ClaimDeconstructor(api_key=None)
    simple_claim = "The Earth is flat."
    propositions = deconstructor.deconstruct(simple_claim)

    assert len(propositions) == 1
    assert propositions[0]["id"] == "P1"
    assert propositions[0]["statement"] == "The Earth is flat"
    assert propositions[0]["importance_weight"] == 1.0


def test_nli_classifier_report_parsing_and_stances():
    classifier = NLIStanceClassifier(api_key=None)
    propositions = [
        {"id": "P1", "statement": "The Earth is flat", "domain": "general", "importance_weight": 1.0}
    ]
    report_md = """
### 🕵️ Detective Report
#### Source 1: [NASA Earth Science](https://nasa.gov/earth)
**Snippet:** Space exploration and satellite photography debunk the idea that Earth is flat; proven to be an oblate spheroid.
#### Source 2: [Nature Astronomy](https://nature.com/articles/123)
**Snippet:** Satellite measurements refute claims of flat Earth geometry.
"""
    matrix = classifier.build_stance_matrix(propositions, report_md)
    assert len(matrix) == 1
    assert matrix[0]["proposition_id"] == "P1"
    assert matrix[0]["status"] == "REFUTED_FALSE"
    assert matrix[0]["primary_stance"] == "refutes"
    assert len(matrix[0]["refuting_sources"]) >= 1


def test_nli_classifier_evidentiary_void():
    classifier = NLIStanceClassifier(api_key=None)
    propositions = [
        {"id": "P1", "statement": "Secret alien base under the Pentagon", "domain": "general", "importance_weight": 1.0}
    ]
    # Empty evidence represents void
    matrix = classifier.build_stance_matrix(propositions, [])
    assert len(matrix) == 1
    assert matrix[0]["status"] == "EVIDENTIARY_VOID"
    assert matrix[0]["primary_stance"] == "neutral"


def test_judge_evidentiary_void_synthesis():
    judge = JudgeAgent(api_key=None)
    query = "Secret facility under Antarctica"
    propositions = [{"id": "P1", "statement": query}]
    nli_matrix = [{
        "proposition_id": "P1",
        "statement": query,
        "status": "EVIDENTIARY_VOID",
        "primary_stance": "neutral",
        "confidence": 20
    }]
    verdict_json = judge.synthesize(
        query=query,
        detective_report="",
        skeptic_critique="",
        propositions=propositions,
        nli_matrix=nli_matrix
    )
    import json
    data = json.loads(verdict_json)
    assert "Evidentiary Void" in data["verdict"] or "Unconfirmed" in data["verdict"]
    assert "atomic_propositions" in data
    assert "nli_matrix" in data


def test_orchestrator_returns_propositions_and_nli():
    orch = Orchestrator()
    res = orch.run("The Earth is flat and orbits Mars", stage_timeout=5.0)

    assert "propositions" in res
    assert "nli_matrix" in res
    assert len(res["propositions"]) >= 2
    assert len(res["nli_matrix"]) == len(res["propositions"])
    assert res["verdict"] is not None
    assert "atomic_propositions" in res["verdict"]
    assert "nli_matrix" in res["verdict"]
