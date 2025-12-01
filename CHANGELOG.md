# Changelog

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
