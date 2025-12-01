# Veritas Submission Checklist

Core Artifacts
- [ ] README enriched (architecture, metrics, benchmarks, deployment, reproducibility)
- [ ] Kaggle writeup (≤1500 words) finalized (Problem, Method, Results, Impact, Future Work)
- [ ] Benchmark snapshot (`evaluation/results_snapshot.json`) committed
- [ ] Screenshots added (Home UI, Verdict w/ Evidence, Bias Radar, Metrics Panel, PDF Export)
- [ ] Demo video (≤3 min) uploaded and linked
- [ ] License file (MIT) added
- [ ] CITATION.cff (optional) added
- [ ] requirements-freeze.txt generated
- [ ] Cloud Run deployment instructions in README

Quality & Reliability
- [ ] All tests passing (pytest 19/19)
- [ ] Fallback path works without API key (manual verification)
- [ ] Cache hit ratio observable after repeat queries
- [ ] Devil's Advocate rerun triggers correctly (test coverage)

Reproducibility
- [ ] Docker build succeeds locally
- [ ] `python -m streamlit run Home.py` works with sample query
- [ ] FastAPI endpoint `/docs` available under uvicorn
- [ ] Environment variables documented (`GEMINI_API_KEY`)

Optional Enhancements (If Time)
- [ ] CHANGELOG.md with v1.0.0 release
- [ ] Screenshot alt text for accessibility
- [ ] Performance timing table (avg stage durations)

Final Pre-Submission
- [ ] No secrets in repo (grep for API keys)
- [ ] README links all artifacts (video, screenshots, notebook, cloud deploy)
- [ ] Tag release `v1.0.0` (annotated)
- [ ] Quick sanity run of `evaluation/runner.py` after freeze
