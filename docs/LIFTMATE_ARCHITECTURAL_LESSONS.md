# 🏛️ Architectural Lessons from LiftMate (`etqadkhan/strava-trainer`)
### Engineering Blueprints to Elevate Veritas into a 10/10 Research-Grade Engine

> **Reference Study**: [etqadkhan/strava-trainer](https://github.com/etqadkhan/strava-trainer) (LiftMate)  
> **Target Project**: [Veritas: The AI Truth Engine](file:///d:/Project/Hackathon_Project/capstone_project/README.md)  
> **Date**: September 2026  

---

## Executive Summary

A deep audit of `etqadkhan/strava-trainer` reveals not just an application, but a **masterclass in production-grade Agentic AI design**. 

While many LLM applications succumb to the "one huge prompt does everything" anti-pattern, LiftMate demonstrates ruthless discipline: **deterministic code handles calculations and data structures, while LLMs handle subjective interpretation and linguistic delivery**.

This document extracts the **7 core architectural patterns that are executed to perfection in LiftMate**, evaluates Veritas's current vulnerabilities, and provides direct implementation blueprints to adopt each pattern in Veritas.

---

## The 7 "Perfect" Architectural Patterns in LiftMate

```
                     LIFTMATE'S CORE SYSTEM DISCIPLINE
 ┌────────────────────────────────────────────────────────────────────────┐
 │ 1. Deterministic Math Engine     ──> Pure Python calculates all metrics│
 │ 2. 3-Tier Self-Learning Resolver ──> Static -> DB Cache -> 1-time LLM  │
 │ 3. Externalized Prompts          ──> Markdown files, zero inline strings│
 │ 4. Schema Provider Defense       ──> Array-of-objects over free dicts  │
 │ 5. Decoupled Ingestion Queue     ──> Webhook (<200ms) -> Async Worker  │
 │ 6. Fixture-Driven Reality Tests  ──> Real captured data over mocks     │
 │ 7. Living Engineering Log        ──> DECISIONS.md tracks every gotcha  │
 └────────────────────────────────────────────────────────────────────────┘
```

---

## 1. "Arithmetic in Pure Python, Interpretation in LLM" (Anti-Hallucination Barrier)

### What LiftMate Does Perfectly
LiftMate never allows the LLM to touch a calculator. All athletic math:
- Volume and tonnage calculation (including bilateral dumbbell multipliers)
- Estimated 1-Rep Max ($e1\text{RM}$ via Brzycki and Epley equations)
- Aerobic decoupling ratio ($Pw:Hr$)
- Heart rate zone thresholds (Karvonen & LTHR)
- Acute:Chronic Workload Ratio (ACWR)

...are calculated in pure, 100% unit-tested Python functions in `app/metrics/`. The Gemini model is passed the resulting numerical digest and is instructed solely to interpret what those numbers mean for the athlete.

### Current Gap in Veritas
In Veritas, [`agents/judge.py`](file:///d:/Project/Hackathon_Project/capstone_project/agents/judge.py#L113-L120) prompts the LLM to invent an integer:
```python
"truth_score": An integer from 0 to 100 (0 = False, 100 = True)
"bias_radar": {"political": int, "emotional": int, "corporate": int}
"confidence_score": int (0-100)
```
The model generates these scores based on subjective impressions. There is no formula connecting the evidence to the score.

### Veritas Adoption Blueprint
Create an **Evidential Math Engine** (`utils/evidential_math.py`):
1. Count supporting, refuting, and neutral evidence units.
2. Weight each evidence piece by its deterministic **Source Tier** ($S = 1.0, A = 0.8, B = 0.5, C = 0.2, F = 0.0$).
3. Compute the **Deterministic Evidence Stance Index**:
   $$\text{Raw Truth Index} = \frac{\sum (w_i \cdot \text{stance}_i)}{\sum w_i} \times 100$$
4. Compute **Variance & Epistemic Uncertainty**: If evidence is conflicting, uncertainty mathematically spikes.
5. **Feed calculated numbers to the Judge**: The Judge interprets and contextualizes the mathematically grounded truth score rather than hallucinating an arbitrary integer.

---

## 2. The 3-Tier Self-Learning Resolver (Zero Maintenance & Cost Control)

### What LiftMate Does Perfectly
LiftMate needed to map exercise names to muscle groups. A static JSON table quickly goes stale, while querying an LLM on every exercise burns tokens. LiftMate built `MuscleMapResolver` with a 3-tier lookup:
1. **Tier 1 (Static Seed JSON)**: Zero latency, zero cost. Checks common exercises.
2. **Tier 2 (Learned Database Row)**: Checks Postgres/SQLite for exercises previously resolved.
3. **Tier 3 (One-Time LLM Classification)**: If unseen, calls Gemini once to classify against an allowed whitelist, then writes to Tier 2.

**Net Result**: Every novel exercise costs exactly **one API call in the history of the universe**, and future queries are instant.

### Current Gap in Veritas
Veritas's [`config/source_tiers.json`](file:///d:/Project/Hackathon_Project/capstone_project/config/source_tiers.json) is a static JSON file with only ~10 domains (`nasa.gov`, `nih.gov`, `britannica.com`). Unknown domains default to generic "B-Tier" heuristics without ever learning or expanding.

### Veritas Adoption Blueprint
Implement `SourceCredibilityResolver` (`utils/source_resolver.py`):
```
                       DOMAIN RESOLUTION PIPELINE
 [Extracted Domain] ──> [1. Static Seed JSON] (Instant hit)
                              │ Miss
                              ▼
                        [2. Local SQLite DB] (Persistent learned cache)
                              │ Miss
                              ▼
                        [3. Gemini Auditor] (Audits domain bias & credibility once)
                              │
                              └──> Saves to SQLite ──> Never queried again!
```
- **Tier 1**: Built-in whitelist of major academic/news publishers.
- **Tier 2**: SQLite database (`data/learned_domains.db`).
- **Tier 3**: Single-shot structured LLM call analyzing domain publisher, fact-check record, and political leaning, validating against allowed tiers (`S|A|B|C|F`) and caching permanently.

---

## 3. Prompts as Versioned External Markdown Files (`prompts/*.md`)

### What LiftMate Does Perfectly
LiftMate has **zero multiline prompt strings embedded inside Python files**. Every prompt lives in `app/prompts/<agent_name>.md`:
- Prompts can be inspected, diffed, linted, and reviewed by non-programmers.
- System prompts are cleanly decoupled from runtime variable injection.
- Prompt versioning in git is clean and does not clutter application logic.

### Current Gap in Veritas
In Veritas, prompts are scattered as multi-line strings across:
- [`agents/detective.py`](file:///d:/Project/Hackathon_Project/capstone_project/agents/detective.py)
- [`agents/skeptic.py`](file:///d:/Project/Hackathon_Project/capstone_project/agents/skeptic.py#L40-L53)
- [`agents/judge.py`](file:///d:/Project/Hackathon_Project/capstone_project/agents/judge.py#L94-L131)
- [`agents/judge.py`](file:///d:/Project/Hackathon_Project/capstone_project/agents/judge.py#L266-L278) (Devil's Advocate)

### Veritas Adoption Blueprint
Create a `prompts/` directory:
- `prompts/skeptic_critique.md`
- `prompts/judge_synthesis.md`
- `prompts/devils_advocate.md`
- `prompts/domain_classifier.md`

Create a lightweight prompt loader utility:
```python
# utils/prompt_loader.py
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parents[1] / "prompts"

def load_prompt(name: str, **kwargs) -> str:
    path = PROMPTS_DIR / f"{name}.md"
    template = path.read_text(encoding="utf-8")
    return template.format(**kwargs) if kwargs else template
```

---

## 4. Schema-Level Defense Against Provider Quirks

### What LiftMate Does Perfectly
In `DECISIONS.md`, LiftMate documented a subtle failure:
> *"Gemini Developer API mode raises `ValueError: additionalProperties is only supported in Gemini Enterprise Agent Platform mode` when schemas use arbitrary key-value mappings (e.g. `dict[str, str]`)."*

Rather than catching the exception and falling back quietly, LiftMate **refactored the schema itself**:
- Replaced `dict[str, str]` with `list[KeyValueParam]` (an array of `{key, value}` objects).
- Arrays of structured objects are universally supported by all Gemini API modes without schema rejection.

### Current Gap in Veritas
In [`schemas/verdict_schema.json`](file:///d:/Project/Hackathon_Project/capstone_project/schemas/verdict_schema.json), `bias_radar` is an object with fixed properties, but if user extensions or follow-up queries add open-ended dictionaries, Gemini's Developer API can fail unpredictably.

### Veritas Adoption Blueprint
- Audit all schemas in [`schemas/`](file:///d:/Project/Hackathon_Project/capstone_project/schemas/) to ensure strict compatibility with Gemini Developer API structured generation.
- Ensure all key-value mappings are represented as typed lists of objects rather than open-ended maps.

---

## 5. Decoupled Ingestion & Background Worker Queue

### What LiftMate Does Perfectly
LiftMate uses a **Split Ingestion / Worker Pattern**:
1. **Webhook Handler**: Answers requests in `< 100ms`, validates identity, pushes payload to Upstash QStash, and returns `HTTP 200`.
2. **Worker Endpoint**: Runs the 10–40 second LLM agent pipeline asynchronously without blocking the user or timing out.

### Current Gap in Veritas
- When a user clicks **"Run Investigation"** in [`main.py`](file:///d:/Project/Hackathon_Project/capstone_project/main.py#L61-L74), Streamlit runs the entire 4-stage pipeline synchronously on the main UI thread.
- If scraping or model generation takes 25+ seconds, the UI appears frozen.
- In [`api/service.py`](file:///d:/Project/Hackathon_Project/capstone_project/api/service.py#L14-L19), `/investigate` is a blocking synchronous POST request that times out under standard HTTP reverse proxies (like Cloudflare or Cloud Run).

### Veritas Adoption Blueprint
1. Add an async task manager or background worker queue in FastAPI:
   - `POST /api/investigations` $\rightarrow$ returns `202 Accepted` with an `investigation_id`.
   - `GET /api/investigations/{id}` $\rightarrow$ returns status (`queued`, `detecting`, `critiquing`, `completed`) and partial trace spans.
2. Streamlit UI polls or uses Server-Sent Events (SSE) to display a fluid stage-by-stage progress animation without blocking.

---

## 6. Fixture-Driven Reality Testing (Real Captured Data)

### What LiftMate Does Perfectly
LiftMate learned the hard way that tests written against idealized mock inputs prove nothing. They captured **four verbatim Hevy exports from real training sessions** into `tests/fixtures/hevy_real_*.txt`. 

Only by running against real data did they discover:
- The footer actually says `hevyapp.com`, not `hevy.com`.
- Bilateral dumbbell weights were halved in user perception.
- Users write journal notes in workout descriptions.

### Current Gap in Veritas
Veritas tests in [`tests/conftest.py`](file:///d:/Project/Hackathon_Project/capstone_project/tests/conftest.py) and [`tests/test_core.py`](file:///d:/Project/Hackathon_Project/capstone_project/tests/test_core.py) rely heavily on synthetic mock strings (e.g. `"Mock report"`, `"Is the Earth flat?"`).

### Veritas Adoption Blueprint
Create `tests/fixtures/`:
- `fixtures/claims/` $\rightarrow$ Real claim inputs from FEVER, Climate-FEVER, and SciFact.
- `fixtures/evidence/` $\rightarrow$ Real scraped HTML dumps and DuckDuckGo API responses containing messy formatting, paywall snippets, and cookie banners.
- Write regression tests verifying that Veritas's extraction and fallback algorithms correctly handle messy real-world HTML.

---

## 7. A Living Engineering Log (`DECISIONS.md`)

### What LiftMate Does Perfectly
LiftMate maintains a comprehensive `DECISIONS.md` file that chronicles every real-world bug, API constraint, architectural compromise, and live finding. It explains **why** code was written a certain way, turning the repository into a transparent, production-grade piece of engineering.

### Veritas Adoption Blueprint
Adopt a dedicated `DECISIONS.md` file in Veritas to record:
- Why the Bounded Adversarial Loop stops at $N=1$.
- Why fallback synthesis is deterministic.
- Why model rotation starts with `gemini-1.5-pro` and cascades to `flash`.
- Live findings from benchmarks and search engine reliability.

---

## Comparison Matrix: Veritas vs. LiftMate Patterns

| Architectural Dimension | LiftMate (`strava-trainer`) | Veritas (Current State) | Veritas (Post-Adoption) |
| :--- | :--- | :--- | :--- |
| **Mathematical Logic** | Pure Python functions (`app/metrics/`) | Prompted into LLM output | Deterministic Evidential Math Engine |
| **Domain Entities** | 3-Tier Self-Learning Resolver | Static JSON (10 domains) | 3-Tier Source Credibility Resolver |
| **Prompt Management** | Externalized `prompts/*.md` | Embedded inline strings | Dedicated `prompts/` directory |
| **Execution Flow** | Async Queue + Background Worker | Synchronous blocking loop | Background Task with Progress Status |
| **Test Fixtures** | Real captured production logs | Synthetic string mocks | Real FEVER/SciFact claim fixtures |
| **Design Documentation** | Comprehensive `DECISIONS.md` | Scattered in writeups | Formal `DECISIONS.md` registry |
