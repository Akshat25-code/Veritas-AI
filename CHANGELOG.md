# Changelog

## [4.0.0] - 2026-12-21

### Changed
- Rebranded the product, API, prompts, telemetry namespace, dossier output, guest identity, share URLs, and deployment defaults as **Tattvya AI**.
- Kept `VeritasBaaSClient` as a one-line Python compatibility alias for existing integrations.
- Corrected README badge URLs to the actual `Akshat25-code/Veritas-AI` GitHub remote and `master` branch while the repository rename remains pending.

### Fixed
- `with_timeout()` no longer blocks during executor shutdown after a timed-out operation, so network fallbacks can return control to the API promptly.

## [3.0.1] - 2026-12-20
*(Consolidates v3.0.1 base commit `5d90668` on 2026-10-09, CI/eval hardening commit `49e0df0` on 2026-12-18, and final release hardening on 2026-12-20.)*

### Added
- `AGENTS.md` repository guide for AI coding agents (architecture, commands, invariants, known gotchas, CI rules).
- Evaluation-dimension test suite (`tests/test_evaluation_dimensions.py`, 15 tests) covering factual accuracy, uncertainty handling, and explanation quality (bringing total suite to 106 tests).
- GitHub Actions CI (`.github/workflows/ci.yml`) runs the evaluation benchmarks and test suite on every push and pull request.
- GitHub issue templates and pull request template under `.github/`.
- README FAQ on fast chat vs. 5-agent council, supported languages, and `truth_score` / `uncertainty_flag`.
- README shields.io badge row for CI (`branch=master`), latest Release, License, Stars, Forks, Benchmarks, Evals, Python, and Tests.

### Fixed
- Entrypoints: `run.bat`, README, and checklist now use `main.py` (removed stale `Home.py` references).
- Dockerfile serves both FastAPI `:8000` and Streamlit `:8501`.
- `pytest.ini` scopes collection to `tests/` (fixes 23 duplicate-basename collection errors from `agent/` vs `data/skills`).
- PDF export: `create_pdf()` accepts `claim=`/`query=`, handles council source shapes, latin-1 safe (no more TypeError/blank sources).
- Council UI uses REAL agent stances/confidences (5/5 incl. ConsensusJudge); added bias radar, ELI5, voice playback, selectable Source Drawer, live metrics.
- Chat history saves audit-derived truth scores (no more hardcoded 95.0); stable `md5` escalation keys.
- LLM gateway: tries requested Gemini model first with fallback rotation (no silent 2.5→1.5 downgrade); honest probe status; added `openai`/`anthropic` deps.
- Judge fallback infers evidence stances + known-fact cues (benchmarks improve offline); deterministic `calculate_bias_axes()`.
- `evaluation/runner.run_ablation_study()` now measures live configs instead of hardcoded numbers.
- BaaS: Firestore backend when `FIREBASE_PROJECT_ID`/credentials set (with `firestore.rules`, `firebase.json`), else SQLite fallback; real ID-token auth added.
- Datasets expanded to 100+ each (FEVER 101, SciFact 100, Climate 100 = 301).
- Memory: optional FAISS cosine search with SequenceMatcher fallback. Tracing: OTLP exporter when `OTEL_EXPORTER_OTLP_ENDPOINT` set.
- `requirements.txt` pinned with bounds; added `faiss-cpu`, `openai`, `anthropic`, OTLP exporter.

## [v1.0.0] - 2025-12-01
### Added
- Multi-agent pipeline: Detective → Skeptic → Judge → Devil's Advocate (conditional re-judge loop).
- Deterministic fallback verdict logic (works without `GEMINI_API_KEY`).
- Source tier mapping with config overrides and suffix heuristics.
- Caching layer (TTL + LRU) for search/scrape with metrics.
- Structured metrics: investigations count, cache hits/misses, hit ratio.
- Tracing span scaffold for future OpenTelemetry exporter.
- Memory layer: session + long-term JSON similarity store.
- Full test suite (19 passing) covering fallbacks, timeouts, advocate rerun, caching, tiers.
- Benchmark harness and snapshot JSON artifacts.
- Streamlit UI redesign (bias radar, evidence list, PDF export, voice output).
- Cloud Run deployment script (PowerShell) and Dockerfile.
- Kaggle submission draft writeup (`KAGGLE_WRITEUP_OUTLINE.md`).
- Reproducibility artifacts: `requirements-freeze.txt`, `LICENSE`, `CITATION.cff`.
- README overhaul (architecture diagram, metrics, fallback behavior, deployment guidance).

### Changed
- JudgeAgent now rotates Gemini models on specific API errors and retries JSON schema corrections.
- Tests updated to use monkeypatch wrapper with descriptor-safe binding for judge rerun counting.

### Notes
- Benchmark pass rate currently low (fallback scoring). Provide a valid `GEMINI_API_KEY` to enable full semantic verdict scoring.
- Future release will integrate OpenTelemetry exporter & richer bias axis computation.

---
Semantic Versioning adopted starting this release.

> Note: Kaggle submission draft moved to `KAGGLE_WRITEUP_OUTLINE.md` (removed duplicated paste here on 2026-10-09).
