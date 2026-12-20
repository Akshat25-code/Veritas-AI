# AGENTS.md

Repository guidance for AI coding agents working in this codebase (`origin`: `https://github.com/Akshat25-code/Veritas-AI`, default branch: `master`, current release target: `v3.0.1`).

> Note on naming: the repository remote is `Akshat25-code/Veritas-AI` and committed Python code uses **Veritas**. Uncommitted planning/design docs (`PLAN.md`, `DESIGN.md`, `FLOW.md`) outline a future **Tattvya v4.0** rebrand; do not rename symbols or URLs unless explicitly requested. For the multi-agent product specification, see [`AGENT.md`](AGENT.md).

## Architecture Overview

The repository contains **two separate pipelines** that are not currently wired together:

1. **Streamlit UI pipeline (`main.py`)** — uses [`utils/llm_gateway.py`](utils/llm_gateway.py) (`UniversalLLMGateway`) and [`utils/baas_client.py`](utils/baas_client.py) (`VeritasBaaSClient`, Firestore with local SQLite fallback at `data/baas_local.db`):
   - **Mode 1 — Fast Fact-Check** ([`agents/mode1_fast_chat.py`](agents/mode1_fast_chat.py)): `FastSourceRetriever` → `FastFactAuditor` → `FastChatResponder` with mandatory `[Source N]` citations and an escalation package.
   - **Mode 2 — 5-Agent Council** ([`agents/council_5agents.py`](agents/council_5agents.py)): `CanonicalSourceHunter` → `LinguisticAuditor` → `ContextAnchor` → `MythDebunker` → `ConsensusJudge` (Bayesian/evidential scoring via `EvidentialMathEngine`). `main.py` runs these agents inline to stream staged progress in `st.status`.
   - **Archive** — persisted dossier/chat index with search, tag filter, public share link, and embeddable HTML badge.

2. **FastAPI / legacy multi-agent pipeline ([`api/service.py`](api/service.py) → [`orchestrator.py`](orchestrator.py))** — calls `google.generativeai` directly:
   - `POST /investigate` runs `ClaimDeconstructor` → `DetectiveAgent` (DuckDuckGo `ddgs`, BeautifulSoup scraping, arXiv/PubMed/Semantic Scholar via [`utils/retrieval/academic.py`](utils/retrieval/academic.py), cached by [`utils/cache.py`](utils/cache.py)) → `SpecialistRouter`/`SpecialistAgent` (up to 2 personas indexed from `agency-agents/` by [`agents/specialist_registry.py`](agents/specialist_registry.py)) → `SkepticAgent` → `NLIStanceClassifier` → `JudgeAgent` → bounded `N=1` Devil's Advocate re-judge when `uncertainty_flag` is `true` → best-effort persistence to [`memory/long_term.py`](memory/long_term.py) and [`observability/metrics.py`](observability/metrics.py).
   - Also exposes `GET /health` and `GET /metrics`. Every stage uses `with_timeout()` ([`utils/timeouts.py`](utils/timeouts.py)).

## Repository Map

| Path | Purpose |
|---|---|
| `main.py` | Streamlit UI entrypoint (Modes 1 & 2 + Archive) |
| `orchestrator.py` | Full multi-agent pipeline behind FastAPI |
| `api/service.py` | FastAPI app (`POST /investigate`, `GET /health`, `GET /metrics`) |
| `agents/` | Mode 1, Mode 2 council, and legacy swarm agents |
| `utils/` | `llm_gateway`, `evidential_math`, `source_resolver`, `baas_client`, `byok`, `cache`, `exporter`, `voice`, `visuals`, `styles`, `timeouts`, `validator`, `prompt_loader`, `memory`, `retrieval/academic` |
| `schemas/` | JSON schemas (`verdict_schema.json`, `skeptic_schema.json`, `advocate_schema.json`) and dataclasses |
| `prompts/` | Externalized Markdown prompt templates loaded via `utils/prompt_loader.py` |
| `config/source_tiers.json` | Domain tier override map used by `JudgeAgent` |
| `memory/long_term.py` | JSON similarity store with optional FAISS hashing-embedding cosine search |
| `observability/` | Structured JSON logger, in-process metrics, optional OTLP tracing |
| `evaluation/` | `runner.py`, `benchmarks.json`, `benchmarks_results_clean.json`, `ablation_results.json`, `datasets/` (301 claims: FEVER 101, SciFact 100, Climate-FEVER 100) |
| `tests/` | 23 pytest modules (106 collected tests), scoped via `pytest.ini` |
| `.github/` | CI workflow (`workflows/ci.yml`), issue templates, PR template |
| `Dockerfile`, `firebase.json`, `firestore.rules`, `deploy_cloud_run.ps1` | Container and cloud deployment assets |

## Common Commands

```powershell
# Install dependencies
pip install -r requirements.txt

# Run Streamlit UI (http://localhost:8501)
python -m streamlit run main.py

# Run FastAPI service (http://localhost:8000/docs)
uvicorn api.service:app --host 0.0.0.0 --port 8000

# Verify test discovery (106 tests; scoped by pytest.ini)
python -Xutf8 -m pytest --collect-only -q

# Run evaluation-dimension benchmark suite (CI step 1, 15 tests)
python -Xutf8 -m pytest tests/test_evaluation_dimensions.py -v

# Run full test suite (CI step 2, 106 tests)
python -Xutf8 -m pytest tests -q

# Run fast offline scoped suite
python -m pytest tests/test_evidential_math.py tests/test_mode1_fast_chat.py tests/test_council_and_baas.py tests/test_llm_gateway.py tests/test_ui_visuals.py tests/test_evaluation_runner.py -q

# Run offline smoke benchmarks
python -Xutf8 evaluation/runner.py
```

On Windows, always pass `-Xutf8` when running pytest or `evaluation/runner.py` to avoid cp1252 encoding errors.

## Core Conventions & Invariants

- **Math in Python, interpretation in LLM**: Do not let LLMs generate numeric truth/confidence/bias scores; compute them in [`utils/evidential_math.py`](utils/evidential_math.py) (`S=1.00, A=0.85, B=0.70, C=0.50, D=0.25, F=0.05`).
- **Offline-first fallbacks**: Every agent stage and gateway call must degrade deterministically without raising when API keys or network egress are unavailable.
- **Schema compliance & bounded retries**: Judge/Skeptic/Advocate outputs validate against `schemas/*.json` with up to 2 corrective retries; Devil's Advocate re-judge is strictly bounded to `N=1`.
- **BYOK privacy**: Never persist API keys server-side or commit `.env` files. Keep `ALLOWED_FRONTIER_MODELS` / `DISALLOWED_OBSOLETE_MODELS` checks intact in `utils/llm_gateway.py`.
- **Test scoping**: Do not remove `testpaths = tests` or `norecursedirs` from [`pytest.ini`](pytest.ini); vendored directories (`agent/`, `data/`, `graphify-out/`, `testsprite_tests/`) contain unrelated files that break unfiltered pytest collection.
- **Safety & encoding**: Escape interpolated user/source text with `_esc()` before injecting into Streamlit `unsafe_allow_html`, and sanitize PDF strings with `_safe_latin()` in `utils/exporter.py` (FPDF core fonts are latin-1 only).
- **Licensing & release hygiene**: Keep `LICENSE` as MIT. Record release changes in `CHANGELOG.md` and keep `README.md` badge URLs targeting real `img.shields.io` endpoints on the actual remote/branch.

## Known Gotchas (Do Not Silently Assume)

- **Default branch is `master`**, not `main`.
- **PubMed key mismatch**: `mode1_fast_chat.py` and `council_5agents.py` read `h.get("pmid")` and `h.get("abstract")`, while `AcademicRetriever.search_pubmed()` returns `url` and `summary` (no `pmid`/`abstract`).
- **Key probe in `utils/llm_gateway.py`**: `validate_key_and_capabilities()` currently instantiates SDK clients without making an HTTP call (unlike legacy `utils/byok.py`).
- **Stubbed council agents**: In `council_5agents.py`, only `LinguisticAuditor` calls `self.gateway.generate()`; `CanonicalSourceHunter`, `ContextAnchor`, `MythDebunker`, and `ConsensusJudge` are deterministic/static.
- **Model fallback overlap**: `gemini-1.0-pro` is listed in `DISALLOWED_OBSOLETE_MODELS` while still present as a fallback candidate in `llm_gateway.py` and `judge.py`.
- **Schema drift**: `schemas/verdict_schema.json` omits tier `"D"` and declares integer `bias_radar` fields, whereas `evidential_math.py` supports tier `"D"` and `calculate_bias_axes()` returns floats.
- **FAISS on Windows**: `memory/long_term.py` may trigger a caught native exception (`0xc0000008`) when importing `faiss` on Python 3.13/Windows and fall back to `SequenceMatcher`.
- **Uncommitted local work**: Before committing, run `git status -s` and stage only files relevant to your task — the working tree may hold in-progress UI/rebrand edits and untracked directories (`agent/`, `data/skills/`, `graphify-out/`, `research/`).

## CI & Change Rules

- [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on every push and pull request on Python 3.11:
  1. `python -Xutf8 -m pytest tests/test_evaluation_dimensions.py -v`
  2. `python -Xutf8 -m pytest tests -q`
- Do **not** modify fact-checking logic, scoring math, evaluation metrics, or `LICENSE` during documentation, CI, or release-hardening tasks.
- Do **not** add placeholder badges or broken links to `README.md`.
- Prefer minimal, targeted edits and verify with the relevant pytest command before finishing.
