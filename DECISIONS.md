# 📜 Veritas: Architectural Decisions Log (DECISIONS.md)

> This document records every major architectural decision, live API constraint, debugging post-mortem, and trade-off in the Veritas project. It serves as the living technical journal of the codebase.

---

## 2026-09-10 — Bounded Adversarial Re-Judge Loop
**Context**: An adversarial agent (Devil's Advocate) was introduced to critique the Judge's initial verdict and detect potential consensus bias or blind spots.  
**Decision**: When the Devil's Advocate returns `uncertainty_flag: true`, the orchestrator re-invokes the Judge with the adversarial critique appended. However, this re-judge cycle is strictly bounded to **$N=1$ iteration**.  
**Rationale**: Unbounded multi-agent debates easily degenerate into cyclic oscillations, doubling latency and risking token exhaustion. A single bounded re-adjudication captures epistemic uncertainty while keeping execution deterministic and within operational cost targets.

---

## 2026-09-11 — Deterministic Fallback & Zero-Key Execution
**Context**: External LLM APIs can face outages, rate limits, or missing API credentials during initial user evaluation.  
**Decision**: Implemented `_judge_fallback()` in [`agents/judge.py`](file:///d:/Project/Hackathon_Project/capstone_project/agents/judge.py#L185-L257). If the Gemini client fails or no API key is provided, the system does not crash or raise an uncaught exception; instead, it deterministically calculates evidence summaries and produces a schema-valid JSON verdict.  
**Trade-off**: Without semantic LLM understanding, fallback scoring relies on domain heuristics and defaults to neutral confidence. However, guaranteeing downstream schema compliance and zero fatal crashes is prioritized.

---

## 2026-09-12 — Strict JSON Schema Validation with Self-Correction Retry
**Context**: LLMs occasionally return markdown prose or hallucinated keys despite system prompt instructions.  
**Decision**: Integrated `jsonschema.validate` against [`schemas/verdict_schema.json`](file:///d:/Project/Hackathon_Project/capstone_project/schemas/verdict_schema.json) and [`schemas/skeptic_schema.json`](file:///d:/Project/Hackathon_Project/capstone_project/schemas/skeptic_schema.json). If validation fails, the agent appends a corrective error prompt and retries up to 2 times before falling back.  
**Live Finding**: Setting `generation_config={"response_mime_type": "application/json"}` on Gemini 1.5 Pro reduces schema parse failures to $<2\%$.

---

## 2026-09-13 — Dynamic Model Rotation
**Context**: Production models can experience transient 404 or capacity errors (e.g. `gemini-1.5-pro-latest`).  
**Decision**: Implemented a fallback rotation queue:
```python
self._model_candidates = [
    'models/gemini-1.5-pro-latest',
    'gemini-1.5-pro',
    'models/gemini-1.5-flash',
    'gemini-1.0-pro'
]
```
If a model call errors with status 404 or unsupported model, the Judge automatically rotates to the next candidate without failing the entire investigation.

---

## 2026-09-14 — In-Memory Thread-Safe LRU+TTL Caching
**Context**: Repeated claims or identical scrape URLs incurred unnecessary network latency and API costs.  
**Decision**: Implemented [`utils/cache.py`](file:///d:/Project/Hackathon_Project/capstone_project/utils/cache.py) with coarse `RLock`, normalized cache keys, automatic TTL expiration (default 600s), and LRU eviction (max 256 entries). Exported hit/miss counters to observability metrics.

---

## 2026-09-16 — Adoption of LiftMate Architectural Patterns (Lessons from `strava-trainer`)
**Context**: Comparative analysis against `etqadkhan/strava-trainer` revealed key architectural improvements to elevate Veritas into a 10/10 research project.  
**Decisions**:
1. **Evidential Arithmetic in Pure Python**: Move numerical truth and bias scoring from arbitrary LLM generation to deterministic Python calculation based on source authority weights and NLI stance counts.
2. **3-Tier Domain Credibility Resolver**: Upgrade `source_tiers.json` from a static 10-domain file to a 3-tier resolver (Static Seed $\rightarrow$ SQLite Persistent Cache $\rightarrow$ One-time Gemini Domain Auditor).
3. **Externalized Prompts (`prompts/*.md`)**: Decouple prompts from Python source code into dedicated markdown files for auditability and clean versioning.
4. **Integration of `agency-agents` Personas**: Implement a semantic domain classifier to route claims to specialized agency personas (e.g., medical, financial, historical) rather than relying on a generic Skeptic.
5. **Standard Benchmark Ingestion**: Expand `evaluation/` from 5 toy queries to 100+ verified claims from FEVER and SciFact.
