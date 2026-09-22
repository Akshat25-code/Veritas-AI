import json
import time

import pytest

from orchestrator import Orchestrator
from utils.cache import LruTtlCache, cache_key
from utils.memory import Memory
from utils.timeouts import with_timeout
from utils.validator import validate_verdict


def _stub_long_term(monkeypatch):
    import memory.long_term as lt
    monkeypatch.setattr(lt, "add_investigation", lambda *a, **k: None, raising=True)
    monkeypatch.setattr(lt, "find_similar", lambda *a, **k: [], raising=True)


def _stub_agents(monkeypatch, *, detective_run=None, detective_fallback=None, skeptic_run=None, judge_run=None, advocate=None):
    from agents.detective import DetectiveAgent
    from agents.skeptic import SkepticAgent
    from agents.judge import JudgeAgent

    monkeypatch.setattr(DetectiveAgent, "run", detective_run or (lambda self, q: "detective report"), raising=True)
    if detective_fallback is not None:
        monkeypatch.setattr(DetectiveAgent, "get_fallback_data", detective_fallback, raising=True)
    monkeypatch.setattr(SkepticAgent, "run", skeptic_run or (lambda self, r: "{}"), raising=True)
    monkeypatch.setattr(JudgeAgent, "run", judge_run or (lambda self, *a, **k: "{}"), raising=True)
    monkeypatch.setattr(JudgeAgent, "play_devils_advocate", advocate or (lambda self, q, v: {"counter_argument": "", "uncertainty_flag": False, "reason": "test"}), raising=True)


# 1-2
@pytest.mark.parametrize(
    "parts,expected",
    [
        (("p", "  Hello "), "p::hello"),
        (("p", 123, None), "p::123::None"),
    ],
    ids=["normalize_strings", "coerce_non_strings"],
)
def test_cache_key_cases(parts, expected):
    assert cache_key(*parts) == expected


# 3-6
@pytest.mark.parametrize(
    "case",
    [
        {"name": "miss_increments", "setup": lambda c, mp: None, "checks": lambda c: (c.get("missing") is None, c.stats()["misses"] == 1)},
        {"name": "hit_increments", "setup": lambda c, mp: c.set("k", "v"), "checks": lambda c: (c.get("k") == "v", c.stats()["hits"] == 1)},
        {
            "name": "evicts_lru",
            "setup": lambda c, mp: (c.set("a", 1), c.set("b", 2), c.get("a"), c.set("c", 3)),
            "checks": lambda c: (c.get("b") is None, c.get("a") == 1, c.get("c") == 3),
        },
        {
            "name": "ttl_expires",
            "setup": lambda c, mp: (mp.setattr(c, "_now", lambda: 1000.0), c.set("k", "v"), c.get("k"), mp.setattr(c, "_now", lambda: 1002.0)),
            "checks": lambda c: (c.get("k") is None,),
        },
    ],
    ids=lambda c: c["name"],
)
def test_lru_ttl_cache_behaviors(case, monkeypatch):
    c = LruTtlCache(maxsize=2, ttl=1.0 if case["name"] == "ttl_expires" else 60.0)
    case["setup"](c, monkeypatch)
    assert all(case["checks"](c))


# 7-9
@pytest.mark.parametrize(
    "mode",
    ["no_timeout", "fallback", "raise"],
)
def test_with_timeout_modes(mode):
    if mode == "no_timeout":
        assert with_timeout(lambda x: x + 1, 1, timeout=None) == 2
        return

    def slow():
        time.sleep(0.05)
        return "done"

    if mode == "fallback":
        assert with_timeout(slow, timeout=0.01, fallback=lambda: "fallback") == "fallback"
    else:
        with pytest.raises(TimeoutError):
            with_timeout(slow, timeout=0.01)


# 10-11
@pytest.mark.parametrize(
    "queries,expect_in,expect_not_in",
    [
        ([], ["No previous context."], []),
        (["q1", "q2", "q3", "q4"], ["q2", "q3", "q4"], ["q1"]),
    ],
    ids=["empty", "last_three"],
)
def test_memory_context_cases(queries, expect_in, expect_not_in):
    m = Memory()
    for q in queries:
        m.add_interaction(q, "r")
    ctx = m.get_context()
    assert all(x in ctx for x in expect_in)
    assert all(x not in ctx for x in expect_not_in)


# 12
def test_validate_verdict_accepts_minimal_valid_verdict():
    validate_verdict(
        {
            "verdict": "Test verdict",
            "truth_score": 50,
            "bias_radar": {"political": 0, "emotional": 0, "corporate": 0},
            "confidence_score": 50,
            "sources_tier": [],
            "eli5": "Short explanation.",
            "related_queries": ["a", "b", "c"],
            "schema_version": "1.0",
            "investigation_id": "test-id",
            "errors": [],
        }
    )


# 13
def test_orchestrator_returns_required_keys(monkeypatch):
    _stub_long_term(monkeypatch)
    _stub_agents(
        monkeypatch,
        skeptic_run=lambda self, r: "{\"summary\": \"ok\", \"biases\": [], \"fallacies\": [], \"missing_context\": [], \"source_reliability\": [], \"coverage_score\": 1, \"schema_version\": \"1.0\"}",
        judge_run=lambda self, *a, **k: json.dumps(
            {
                "verdict": "ok",
                "truth_score": 50,
                "bias_radar": {"political": 0, "emotional": 0, "corporate": 0},
                "confidence_score": 50,
                "sources_tier": [],
                "eli5": "ok",
                "related_queries": ["a", "b", "c"],
                "schema_version": "1.0",
                "investigation_id": k.get("investigation_id") or "x",
                "errors": [],
            }
        ),
    )
    out = Orchestrator().run("q", api_key=None, stage_timeout=1)
    assert all(k in out for k in ("investigation_id", "detective_report", "skeptic_critique", "verdict_json", "verdict", "advocate", "related"))


# 14
def test_orchestrator_detective_fallback_used_on_timeout(monkeypatch):
    _stub_long_term(monkeypatch)
    _stub_agents(
        monkeypatch,
        detective_run=lambda self, q: (time.sleep(0.05), "never")[1],
        detective_fallback=lambda self, q: [{"title": "t", "href": "h", "body": "b"}],
    )
    out = Orchestrator().run("q", api_key=None, stage_timeout=0.01)
    assert "fallback" in out["detective_report"].lower()


# 15
def test_api_health_route_returns_ok(monkeypatch):
    from fastapi.testclient import TestClient
    import api.service as svc

    monkeypatch.setattr(svc.orch, "run", lambda q: {"ok": True, "query": q}, raising=True)
    assert TestClient(svc.app).get("/health").json() == {"status": "ok"}
