# ⚖️ Veritas: The AI Truth Engine · v3.0.1

> **"Trust, but verify."** — A multi-agent epistemic truth engine that grounds every claim in primary sources, scores it with Bayesian math, and shows its work.

[![Tests](https://img.shields.io/badge/tests-91%20passing-brightgreen)](tests/)
[![Benchmarks](https://img.shields.io/badge/benchmarks-5%2F5%20offline-brightgreen)](evaluation/benchmarks_results_clean.json)
[![Evals](https://img.shields.io/badge/eval%20claims-301-blue)](evaluation/datasets/)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](requirements.txt)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

![Veritas home UI](docs/home_page.png)

**Reliability by design:** every stage has timeout + deterministic fallback — verdicts generate even with **no API key** (offline canonical registries + tier-weighted scoring).

---

## 📑 Table of Contents

- [Why Veritas](#-why-veritas)
- [Two modes](#-two-modes)
- [Features](#-features)
- [Architecture](#-architecture)
- [Truth math](#-truth-math)
- [Quickstart](#-quickstart-how-to-run)
- [BYOK providers](#-byok-providers)
- [Testing & benchmarks](#-testing--benchmarks-how-to-test)
- [Deployment](#-deployment)
- [Project structure](#-project-structure)
- [API reference](#-api-reference)
- [Configuration](#-configuration)
- [Screenshots](#-screenshots)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [Citation & license](#-citation--license)

---

## 🧠 Why Veritas

Single-LLM fact-checks hallucinate citations and hide uncertainty. Veritas splits the job:

| Agent | Role |
|---|---|
| 🕵️ Detective | DuckDuckGo + scrape + arXiv/PubMed/Semantic Scholar, TTL+LRU cached |
| 🎓 Specialists | 2 domain personas routed per claim (`agency-agents/`) |
| 🤨 Skeptic | Fallacy / bias / missing-context critique, schema-validated |
| ⚖️ Judge | Bayesian synthesis → `truth_score 0–100`, `confidence`, `bias_radar`, JSON-validated with rotation + retry |
| 😈 Devil's Advocate | Counter-argument; `uncertainty_flag` triggers **one bounded re-judge** |
| 🧩 Deconstructor + NLI | Atomic propositions + SUPPORTS/REFUTES/NEUTRAL/EVIDENTIARY_VOID matrix |

Result: **auditable verdict JSON** with sources, tiers, and uncertainty — not a black-box paragraph.

---

## 🔀 Two modes

**Mode 1 · Conversational Fact-Check (`agents/mode1_fast_chat.py`)** — 3 micro-agents in <3.5s:
`FastSourceRetriever` (Gita/Vedas registry + PubMed + archives) → `FastFactAuditor` (e.g. refutes "Gita guarantees results") → `FastChatResponder` (mandatory `[Source N]` pills + drawer + Escalate button + ELI5 + voice).

**Mode 2 · Serious 5-Agent Council (`agents/council_5agents.py`)** — publication dossier:
1. Canonical Source Hunter (shlokas, gazettes, papers)
2. Linguistic Auditor (Sanskrit *Dhatu*, translation fidelity)
3. Historical Context Anchor (era, audience, anti-anachronism)
4. Myth Debunker (WhatsApp forwards, *Prakshepa*, fakes)
5. Consensus Judge (Bayesian 0–100 + uncertainty + matrix + PDF/share/badge)

---

## 🌟 Features

### The Big 6
1. **Truth Radar** — deterministic political/emotional/corporate axes (`calculate_bias_axes`), Plotly radar in dossier.
2. **Devil's Advocate** — bounded `N=1` re-judge on `uncertainty_flag`.
3. **Deep Search** — live DDGS + BS4 + academic APIs, cached.
4. **Voice Mode** — gTTS playback in chat + dossier (graceful offline warning).
5. **PDF Export** — `ReportGenerator.create_pdf(claim|query=…)` handles council + chat sources, latin-1 safe.
6. **ELI5 Mode** — expanders in both modes.

### Resilience & observability
- Per-stage `with_timeout` + fallback; JSON-schema validation + 2 corrective retries; Gemini model rotation.
- Source tiers `S=1.00 A=0.85 B=0.70 C=0.50 D=0.25 F=0.05` with static-seed → SQLite → rule auditor.
- Metrics: `total_investigations`, `cache_hits/misses/hit_ratio` (sidebar + `/metrics`); JSON logs; OTLP tracing when `OTEL_EXPORTER_OTLP_ENDPOINT` set.
- Memory: session + long-term JSON with optional FAISS cosine search (hashing embeddings, no network).

---

## 🧬 Architecture

```mermaid
flowchart TD
    A[Claim] --> B{Mode}
    B -->|Chat| C[Retriever → Auditor → Responder + pills/drawer]
    B -->|Serious| D[5-Agent Council → Bayesian synthesis]
    C --> E[Escalate to Serious]
    D --> F[Dossier: gauge + matrix + radar + PDF/share/badge]
    A --> G[Legacy pipeline: Detective → Specialists → Skeptic → NLI → Judge → Advocate → re-judge]
    G --> H[Verdict JSON + memory + metrics]
    F --> H
```

```mermaid
stateDiagram-v2
    [*] --> Chat
    Chat --> Serious: Escalate
    Serious --> Library: Auto-save dossier
    Chat --> Library: Auto-save chat
```

Math lives in Python, interpretation in LLM — scores never hallucinated.

---

## 📐 Truth math

Tier weights: `W(S)=1.00, W(A)=0.85, W(B)=0.70, W(C)=0.50, W(D)=0.25, W(F)=0.05`

Stance fusion over agents `j`: `m(p) = Σ W·c·S / Σ W·c`, `S∈{-1,0,+1}`

`Truth T = 50·(m+1) ∈ [0,100]` · `Confidence C = coverage·(1−0.6·conflict)·100` · `Uncertainty U = 100−C`

Bias axes from text + tier mix (no LLM numbers): emotional ↑ on sensational cues, corporate ↑ on C/D/F dominance, political ↑ on low tier diversity.

---

## 🚀 Quickstart — how to run

**Prereqs:** Python 3.10+, `pip`. No API key needed (offline fallback works).

```powershell
git clone https://github.com/Akshat25-code/Veritas-AI.git
cd Veritas-AI
pip install -r requirements.txt
Copy-Item .env.example .env   # optional — fill keys for semantic scoring
```

**Option A — Full UI (recommended):**
```powershell
python -m streamlit run main.py
# open http://localhost:8501
```

**Option B — API only:**
```powershell
uvicorn api.service:app --host 0.0.0.0 --port 8000
# open http://localhost:8000/docs
```

**Option C — Both via Docker:**
```powershell
docker build -t veritas:latest .
docker run -p 8000:8000 -p 8501:8501 veritas:latest
```

Or double-click `run.bat` (runs `streamlit run main.py`).

**First run tour:** Chat a suggestion chip (e.g. *“Do vaccines cause autism?”*) → open Source Drawer → *Escalate to Serious Mode* → *Convene 5-Agent Council* → gauge/matrix/radar → Download PDF → Library auto-saves.

---

## 🔑 BYOK providers

Keys stay in browser session only (zero server persistence). Sidebar vault validates format + blocks weak models.

| Provider | Default model | Key format |
|---|---|---|
| Google Gemini | `gemini-2.5-flash` | `AIzaSy…` |
| OpenAI | `gpt-4o` | `sk-…` |
| Anthropic | `claude-3-5-sonnet-20241022` | `sk-ant-…` |
| Moonshot Kimi | `moonshot-v1-32k` | `sk-…` |
| DeepSeek | `deepseek-chat` | `sk-…` |
| Groq | `llama-3.3-70b-versatile` | `sk-…` |

Blocked: `gpt-3.5*`, `claude-2*`, `gemini-1.0*`, `llama-2-7b*` (gatekeeper requires frontier reasoning).

---

## 🧪 Testing & benchmarks — how to test

Scoped config in `pytest.ini` (`testpaths=tests`, ignores skill vendored trees).

```powershell
# Fast scoped suite (29 tests, ~6s)
python -m pytest tests/test_evidential_math.py tests/test_mode1_fast_chat.py tests/test_council_and_baas.py tests/test_llm_gateway.py tests/test_ui_visuals.py tests/test_evaluation_runner.py -q

# Full suite (91 tests, ~65s, network for retrieval)
python -Xutf8 -m pytest tests -q

# Collect-only sanity (no more duplicate-basename errors)
python -Xutf8 -m pytest --collect-only -q
```

**Benchmarks (offline deterministic, UTF-8 on Windows):**
```powershell
python -Xutf8 evaluation/runner.py
type evaluation\benchmarks_results_clean.json
```
Current: **5/5 smoke queries pass offline** (fallback stance cues + known-fact map). With `GEMINI_API_KEY`, semantic scoring improves further.

**Evals:** `evaluation/datasets/` = **301 claims** (FEVER 101, SciFact 100, Climate 100). `run_ablation_study()` measures zero-shot vs single-RAG vs swarm live (historical API-key numbers archived in `evaluation/ablation_results.json`). Dataset eval: `run_dataset_evaluation("fever", max_samples=N)`.

---

## 📦 Deployment

- **Cloud Run (API):** `./deploy_cloud_run.ps1 -ProjectId YOUR_GCP_PROJECT -ServiceName veritas-api -Region us-central1` (set `GEMINI_API_KEY` env).
- **Firebase BaaS:** create project → enable Google Auth + Firestore → `firebase deploy --only firestore:rules` (`firestore.rules`) → set `FIREBASE_PROJECT_ID` + `FIREBASE_CREDENTIALS_JSON` → sidebar *Production Firebase sign-in* with ID token. Unset = local SQLite fallback (`data/baas_local.db`).
- **Frontend:** `firebase.json` hosting stub + Cloudflare Pages (300+ edge cities); point `/share/*` to public dossiers. Details: `docs/DEPLOYMENT.md`.

---

## 📁 Project structure

```
main.py                    # Streamlit UI (chat / serious / library + hero + footer)
orchestrator.py            # Legacy Detective→…→Advocate pipeline (FastAPI backend)
api/service.py             # POST /investigate, GET /health, /metrics
agents/                    # detective, skeptic, judge, deconstructor, nli, specialists, mode1_fast_chat, council_5agents
utils/                     # llm_gateway, evidential_math (+bias), source_resolver, cache, memory, exporter, voice, visuals, styles, baas_client
schemas/                   # verdict/skeptic/advocate JSON schemas
prompts/                   # externalized LLM prompts
memory/                    # long-term store (+optional FAISS)
observability/             # logger, metrics, tracing (OTLP)
evaluation/                # runner, benchmarks.json, *_clean.json, ablation_results.json, datasets/ (301)
tests/                     # 91 tests (pytest.ini scoped)
config/source_tiers.json   # tier overrides
docs/                      # DEPLOYMENT, SCREENSHOTS, SUBMISSION_CHECKLIST, RESEARCH_PAPER
Dockerfile / firebase.json / firestore.rules / deploy_cloud_run.ps1
```

---

## 🔌 API reference

`POST /investigate` `{query, api_key?, stage_timeout?}` → `{investigation_id, propositions, nli_matrix, detective_report, specialists, skeptic_critique, verdict_json, verdict, advocate, related}`

`GET /health` → `{status: ok}` · `GET /metrics` → investigations + cache hit ratio.

---

## ⚙️ Configuration

| Var | Purpose | Default |
|---|---|---|
| `GEMINI_API_KEY` (+ `OPENAI/ANTHROPIC/KIMI/DEEPSEEK/GROQ_API_KEY`) | Semantic scoring (optional) | offline fallback |
| `FIREBASE_PROJECT_ID`, `FIREBASE_CREDENTIALS_JSON` | Firestore backend | local SQLite |
| `ENABLE_TRACING`, `OTEL_EXPORTER_OTLP_ENDPOINT` | Tracing | local logs |
| Copy `.env.example` → `.env`. Never commit keys (`.dockerignore` excludes `.env`). |

---

## 📸 Screenshots

- `docs/home_page.png` — landing/chat (present)
- `docs/veritas_thumbnail.png` — console (present)
- `docs/verdict_view.png`, `docs/report_sample.png` — capture from Serious Mode (see `docs/SCREENSHOTS.md`)

---

## 🗺️ Roadmap

`PLAN.md` Phases 1–5 + 6.1 done (gateway, chat, council, BaaS dual-backend, 10/10 glassmorphic UI, 91 tests, 301 eval claims, 100% offline benchmarks). Left: 6.2 production Cloudflare deploy + demo video + verdict screenshots (need owner credentials). See `ROADMAP.md`, `docs/SUBMISSION_CHECKLIST.md`.

---

## 🤝 Contributing

Open an issue first for major changes. Improvements welcome: bias axes, embeddings, tracing exporter, more registries. Run scoped tests before PR.

---

## 📄 Citation & license

MIT (`LICENSE`). Academic use → cite `CITATION.cff`. Version: see `CHANGELOG.md` (current **v3.0.1**). Submission tasks: `docs/SUBMISSION_CHECKLIST.md`.
