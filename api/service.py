import uuid
from typing import Optional
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from orchestrator import Orchestrator
from observability.metrics import get_metrics

app = FastAPI(title="Tattvya AI API (BYOK Supported)")
orch = Orchestrator()


class InvestigateRequest(BaseModel):
    query: str
    api_key: Optional[str] = None
    stage_timeout: Optional[float] = 25.0


def _offline_investigation(query: str) -> dict:
    """Return the API's deterministic no-key response without network work."""
    investigation_id = str(uuid.uuid4())
    verdict = {
        "verdict": "INSUFFICIENT_EVIDENCE_OFFLINE",
        "truth_score": 50,
        "confidence_score": 20,
        "bias_radar": {"political": 0, "emotional": 0, "corporate": 0},
        "sources_tier": [],
        "atomic_propositions": [{"id": "P1", "statement": query, "importance_weight": 1.0}],
        "nli_matrix": [],
        "eli5": "No verified provider key was supplied, so Tattvya AI did not make network claims.",
        "related_queries": [],
        "schema_version": "1.0",
        "investigation_id": investigation_id,
        "errors": ["offline_fallback"],
    }
    return {
        "investigation_id": investigation_id,
        "propositions": verdict["atomic_propositions"],
        "nli_matrix": [],
        "detective_report": "Offline deterministic fallback; no external sources were requested.",
        "specialists": [],
        "skeptic_critique": "Offline deterministic fallback.",
        "verdict_json": verdict,
        "verdict": verdict,
        "advocate": {"counter_argument": "No network evidence was retrieved.", "uncertainty_flag": True, "reason": "offline_fallback"},
        "related": [],
    }


@app.post("/investigate")
def investigate(req: InvestigateRequest, x_api_key: Optional[str] = Header(default=None)):
    if not req.query:
        raise HTTPException(status_code=400, detail="query is required")
    supplied_key = (req.api_key or x_api_key or "").strip()
    # This legacy pipeline talks directly to Gemini. Reject obviously malformed
    # values before constructing agents so a typo (or a test placeholder) uses
    # the deterministic offline fallback instead of attempting several network
    # calls that can each consume the stage timeout.
    active_key = supplied_key if supplied_key.startswith("AIza") and len(supplied_key) >= 35 else None
    # A no-key request is explicitly supported by the offline-first contract.
    # Do not start retrieval threads that may block on unavailable egress.
    result = (
        orch.run(req.query, api_key=active_key, stage_timeout=req.stage_timeout)
        if active_key
        else _offline_investigation(req.query)
    )
    return result


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    return get_metrics()
