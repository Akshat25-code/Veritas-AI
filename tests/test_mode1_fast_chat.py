import pytest
from agents.mode1_fast_chat import (
    FastSourceRetriever,
    FastFactAuditor,
    FastChatResponder,
    Mode1FastChatOrchestrator,
    CANONICAL_SCRIPTURE_REGISTRY
)
from utils.llm_gateway import UniversalLLMGateway

def test_scripture_retriever_gita():
    retriever = FastSourceRetriever()
    results = retriever.retrieve("What does Gita 2.47 say about duty and fruits?")
    assert len(results) >= 1
    top = results[0]
    assert "Bhagavad Gita" in top["title"]
    assert "कर्मण्येवाधिकारस्ते" in top["original_text"]
    assert top["tier"] == "S"
    assert "Gita Press" in top["edition"]

def test_scripture_retriever_rigveda():
    retriever = FastSourceRetriever()
    results = retriever.retrieve("What is the meaning of Ekam Sat Vipra Bahudha Vadanti?")
    assert len(results) >= 1
    found = any("Rigveda" in r["title"] for r in results)
    assert found

def test_fast_fact_auditor_flags_contradiction():
    auditor = FastFactAuditor()
    sources = [CANONICAL_SCRIPTURE_REGISTRY["gita 2.47"]]
    
    # False claim
    report = auditor.audit("Gita 2.47 says you must get guaranteed results for your action", sources)
    assert report["overall_status"] == "REFUTED"
    assert len(report["findings"]) > 0
    assert "CONTRADICTED" in report["findings"][0]["status"]

def test_fast_fact_auditor_approves_accurate():
    auditor = FastFactAuditor()
    sources = [CANONICAL_SCRIPTURE_REGISTRY["gita 2.47"]]
    
    # Accurate claim
    report = auditor.audit("Gita 2.47 teaches Nishkama Karma without attachment to fruits", sources)
    assert report["overall_status"] == "VERIFIED_ACCURATE"

def test_mode1_orchestrator_mandatory_citations_and_escalation():
    orch = Mode1FastChatOrchestrator(provider="openai", api_key="mock_offline_key", model="gpt-4o")
    result = orch.process("Tell me about Gita 2.47")

    assert "response" in result
    assert "sources" in result
    assert len(result["sources"]) >= 1
    # Check that source citation tag is in response
    assert "[Source" in result["response"]
    
    # Check escalation package
    esc = result.get("escalation_package")
    assert esc is not None
    assert esc["claim"] == "Tell me about Gita 2.47"
    assert len(esc["sources"]) >= 1
