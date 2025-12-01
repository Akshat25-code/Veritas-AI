import json
from orchestrator import Orchestrator


def test_orchestrator_timeout_fallbacks(monkeypatch):
    # Force tiny timeout to trigger fallbacks
    orch = Orchestrator()

    # Monkeypatch detective to sleep long
    def slow_detective_run(self, q):
        import time
        time.sleep(2)
        return "SLOW"

    from agents import detective as det_mod
    monkeypatch.setattr(det_mod.DetectiveAgent, 'run', slow_detective_run)

    out = orch.run("Does timeout work?", api_key=None, stage_timeout=0.5)

    # Verify structure exists and not None
    assert isinstance(out, dict)
    assert 'verdict_json' in out
    verdict = json.loads(out['verdict_json']) if isinstance(out['verdict_json'], str) else out['verdict_json']
    assert isinstance(verdict, dict)
    assert 'verdict' in verdict
    assert 'truth_score' in verdict
