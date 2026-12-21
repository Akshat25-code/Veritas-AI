# Tattvya AI Submission Checklist (honest status 2026-10-09)

Core Artifacts
- [x] README enriched (architecture, metrics, benchmarks, deployment, reproducibility)
- [x] Kaggle writeup finalized (see `KAGGLE_WRITEUP_OUTLINE.md`)
- [x] Benchmark snapshot (`evaluation/results_snapshot.json`) committed
- [ ] Screenshots: `home_page.png` + `images/ui-chat.png` present; `verdict_view.png` / `report_sample.png` still TODO (see `docs/SCREENSHOTS.md`)
- [ ] Demo video (≤3 min) uploaded and linked — TODO (no video file/URL in repo yet)
- [x] License file (MIT) added
- [x] CITATION.cff added
- [x] requirements-freeze.txt generated (refresh via `pip freeze > requirements-freeze.txt`)
- [x] Cloud Run + Docker (API `:8000` + UI `:8501`) instructions in README + `docs/DEPLOYMENT.md`

Quality & Reliability
- [x] Scoped suite passes: `pytest.ini` (`testpaths=tests`) — run `python -m pytest tests/test_evidential_math.py tests/test_mode1_fast_chat.py tests/test_council_and_baas.py tests/test_llm_gateway.py tests/test_ui_visuals.py -q`
- [x] Fallback path works without API key (deterministic verdict + stance cues)
- [x] Cache hit ratio observable (sidebar metrics + `/metrics`)
- [x] Devil's Advocate rerun triggers correctly (test coverage)

Reproducibility
- [ ] Docker build succeeds locally — TODO verify on maintainer machine (`docker build -t tattvya-ai:latest .`)
- [x] `python -m streamlit run main.py` works with sample query
- [x] FastAPI endpoint `/docs` available under uvicorn
- [x] Environment variables documented (`.env.example`, `GEMINI_API_KEY` / BYOK / `FIREBASE_PROJECT_ID` / `OTEL_EXPORTER_OTLP_ENDPOINT`)

Final Pre-Submission
- [x] No secrets in repo (BYOK only; `.env` has no keys; `.dockerignore` excludes `.env`)
- [ ] README links all artifacts (video + verdict screenshots pending)
- [ ] Tag release `v1.0.0`+`v3.0.1` (annotated) — TODO `git tag`
- [ ] Quick sanity run of `evaluation/runner.py` after freeze (needs API key for semantic scores)
