from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from orchestrator import Orchestrator
from observability.metrics import get_metrics

app = FastAPI(title="Veritas API")
orch = Orchestrator()


class InvestigateRequest(BaseModel):
    query: str


@app.post("/investigate")
def investigate(req: InvestigateRequest):
    if not req.query:
        raise HTTPException(status_code=400, detail="query is required")
    result = orch.run(req.query)
    return result


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    return get_metrics()
