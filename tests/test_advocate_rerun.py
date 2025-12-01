import json
from orchestrator import Orchestrator
from agents.detective import DetectiveAgent


class _MockJudgeRun:
    """Helper to count judge invocations by wrapping original method."""
    def __init__(self, original):
        self.original = original
        self.calls = 0

    # Implement descriptor protocol so accessing on an instance returns a bound callable.
    def __get__(self, instance, owner):  # pragma: no cover - trivial binding logic
        if instance is None:
            return self
        def bound(*args, **kwargs):
            self.calls += 1
            return self.original(instance, *args, **kwargs)
        return bound

    # Allow direct calling if invoked on the class (unlikely in our test scenario)
    def __call__(self, *args, **kwargs):
        self.calls += 1
        return self.original(*args, **kwargs)


def test_advocate_uncertainty_triggers_rerun(monkeypatch):
    orch = Orchestrator()

    # Speed up test by stubbing network-dependent detective methods
    def fast_search(self, query, max_results=5):
        return [
            {"title": "Stub Source", "href": "https://example.com", "body": "Stub body"},
            {"title": "Stub Source 2", "href": "https://example.org", "body": "More stub"},
        ]
    def fast_scrape(self, url):
        return "Stub scraped content for " + url
    monkeypatch.setattr(DetectiveAgent, "search", fast_search, raising=True)
    monkeypatch.setattr(DetectiveAgent, "scrape_url", fast_scrape, raising=True)

    # Force the Devil's Advocate to flag uncertainty
    def fake_advocate(self, query, verdict_text):
        return {"counter_argument": "Potential overlooked variable.", "uncertainty_flag": True, "reason": "test"}

    from agents.judge import JudgeAgent
    monkeypatch.setattr(JudgeAgent, "play_devils_advocate", fake_advocate, raising=True)

    # Wrap JudgeAgent.run to count invocations
    orig_run = JudgeAgent.run
    wrapper = _MockJudgeRun(orig_run)
    monkeypatch.setattr(JudgeAgent, "run", wrapper, raising=True)

    out = orch.run("Is water dry?", api_key=None, stage_timeout=10)
    assert wrapper.calls >= 2, "Judge should have been invoked at least twice due to advocate uncertainty"
    verdict = json.loads(out["verdict_json"]) if isinstance(out["verdict_json"], str) else out["verdict"]
    assert "verdict" in verdict