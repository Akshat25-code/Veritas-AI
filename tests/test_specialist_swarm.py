import pytest
from agents.specialist_registry import GLOBAL_SPECIALIST_REGISTRY, AgentPersona
from agents.specialist_router import GLOBAL_SPECIALIST_ROUTER
from agents.specialist_agent import SpecialistAgent
from orchestrator import Orchestrator


def test_registry_indexes_personas():
    count = GLOBAL_SPECIALIST_REGISTRY.total_count
    assert count >= 20, f"Expected at least 20 personas, got {count}"
    
    # Check that common categories exist
    academic_personas = GLOBAL_SPECIALIST_REGISTRY.get_by_category("academic")
    assert len(academic_personas) > 0


def test_domain_classification():
    domain_cases = [
        ("The COVID-19 mRNA vaccine causes myocarditis in young adults", "biomedical"),
        ("The Supreme Court ruling violated the 14th Amendment", "legal_governance"),
        ("Inflation rose by 8% due to central bank interest rate cuts", "financial_economic"),
        ("The Treaty of Versailles in 1919 imposed severe reparations on Germany", "history_culture"),
        ("Ethereum smart contracts use proof of stake consensus algorithm", "technology_ai_crypto"),
    ]
    for claim, expected_domain in domain_cases:
        domain, conf = GLOBAL_SPECIALIST_ROUTER.classify_domain(claim)
        assert domain == expected_domain, f"Claim '{claim}' classified as {domain}, expected {expected_domain}"
        assert conf > 0.4


def test_specialist_router_selection():
    claim = "Drinking green tea cures viral respiratory infections"
    specialists = GLOBAL_SPECIALIST_ROUTER.select_specialists(claim, max_agents=2)
    assert len(specialists) == 2
    for s in specialists:
        assert isinstance(s, AgentPersona)
        assert s.name
        assert s.system_prompt


def test_specialist_agent_fallback_execution():
    persona = GLOBAL_SPECIALIST_REGISTRY.get_persona("academic-historian")
    if not persona:
        persona = list(GLOBAL_SPECIALIST_REGISTRY._personas.values())[0]
    
    agent = SpecialistAgent(persona, api_key=None)
    res = agent.evaluate("Is the Earth flat?", "Detective report: NASA imagery confirms oblate spheroid.")
    
    assert isinstance(res, dict)
    assert "specialist_id" in res
    assert "specialist_name" in res
    assert "domain" in res
    assert "assessment" in res
    assert isinstance(res.get("methodological_critique"), list)
    assert res.get("recommended_stance") == "refutes"


def test_orchestrator_includes_specialists(monkeypatch):
    from unittest.mock import MagicMock
    orch = Orchestrator()
    # Run a simple query with fallback mode (no api key)
    res = orch.run("Is the Earth flat?", api_key=None, stage_timeout=5.0)
    assert "specialists" in res
    assert isinstance(res["specialists"], list)
    assert len(res["specialists"]) >= 1
    for spec in res["specialists"]:
        assert "specialist_name" in spec
        assert "assessment" in spec
