from typing import Optional
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from orchestrator import Orchestrator
from observability.metrics import get_metrics

app = FastAPI(title="Veritas API (BYOK Supported)")
orch = Orchestrator()


class InvestigateRequest(BaseModel):
    query: str
    api_key: Optional[str] = None
    stage_timeout: Optional[float] = 25.0


@app.post("/investigate")
def investigate(req: InvestigateRequest, x_api_key: Optional[str] = Header(default=None)):
    if not req.query:
        raise HTTPException(status_code=400, detail="query is required")
    active_key = req.api_key or x_api_key
    result = orch.run(req.query, api_key=active_key, stage_timeout=req.stage_timeout)
    return result


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    return get_metrics()
