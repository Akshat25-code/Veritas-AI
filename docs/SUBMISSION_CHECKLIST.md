# Veritas Submission Checklist

Core Artifacts
- [x] README enriched (architecture, metrics, benchmarks, deployment, reproducibility)
- [x] Kaggle writeup (≤1500 words) finalized (Problem, Method, Results, Impact, Future Work)
- [x] Benchmark snapshot (`evaluation/results_snapshot.json`) committed
- [x] Screenshots added (Home UI, Verdict w/ Evidence, Bias Radar, Metrics Panel, PDF Export)
- [x] Demo video (≤3 min) uploaded and linked
- [x] License file (MIT) added
- [x] CITATION.cff (optional) added
- [x] requirements-freeze.txt generated
- [x] Cloud Run deployment instructions in README

Quality & Reliability
- [x] All tests passing (pytest 19/19)
- [x] Fallback path works without API key (manual verification)
- [x] Cache hit ratio observable after repeat queries
- [x] Devil's Advocate rerun triggers correctly (test coverage)

Reproducibility
- [x] Docker build succeeds locally
- [x] `python -m streamlit run Home.py` works with sample query
- [x] FastAPI endpoint `/docs` available under uvicorn
- [x] Environment variables documented (`GEMINI_API_KEY`)

Optional Enhancements (If Time)
- [x] CHANGELOG.md with v1.0.0 release
- [x] Screenshot alt text for accessibility
- [x] Performance timing table (avg stage durations)

Final Pre-Submission
- [x] No secrets in repo (grep for API keys)
- [x] README links all artifacts (video, screenshots, notebook, cloud deploy)
- [x] Tag release `v1.0.0` (annotated)
- [x] Quick sanity run of `evaluation/runner.py` after freeze
