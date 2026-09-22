# 👁️ Veritas: The AI Truth Engine <span style="font-size:0.8em;">v1.0.0</span>

> **"Trust, but verify."**

Veritas is a multi-agent adversarial truth assessment engine for the **Kaggle Agents Intensive Capstone**. It combines deep retrieval, structured skepticism, deterministic fallbacks, adversarial challenge loops, and transparent metrics to produce evidence-backed verdicts you can inspect and audit.

> Reliability by design: Every stage has a timeout + fallback; verdicts still generate even with no API key.

![Veritas UI Placeholder – replace with docs/ui_verdict.png](https://via.placeholder.com/800x450.png?text=Add+Verdict+Screenshot)

## 🧬 Architecture
```mermaid
flowchart TD
    A[Claim Input] --> B[Detective\nSearch & Scrape + Cache]
    B --> C[Skeptic\nBias/Fallacy Critique]
    C --> D[Judge\nModel Rotation + Schema Validation + Fallback]
    D --> E[Devil's Advocate\nCounter Argument]
    E -->|uncertainty flag| D
    D --> F[Structured Verdict JSON]
    F --> G[Session + Long-Term Memory]
    G --> B
```

## 🌟 Features

### Core Intelligence
-   **🕵️ Detective Agent**: Performs deep multi-source web scraping (DuckDuckGo + Requests). Includes robust fallback mechanisms for offline reliability.
-   **🤨 Skeptic Agent**: Cross-examines findings to identify logical fallacies and missing context.
-   **⚖️ Judge Agent**: Synthesizes evidence into a final verdict with a confidence score.

### The "Big 6" Capabilities
1.  **Truth Radar**: A 4-axis spider chart visualizing Political, Emotional, and Corporate bias.
2.  **Devil's Advocate**: An AI adversary that argues against the consensus to highlight "unknown unknowns".
3.  **Deep Search**: Real-time web scraping with content extraction.
4.  **Voice Mode**: Text-to-Speech (TTS) playback of verdicts.
5.  **PDF Export**: Generate professional investigation reports.
6.  **ELI5 Mode**: Simplifies complex topics for broader accessibility.

### Adversarial Re‑Judge Loop
Devil's Advocate analyzes the initial verdict. If it flags uncertainty (`uncertainty_flag: true`), the Judge is invoked once more (bounded loop) to refine the result. This prevents infinite cycling while surfacing epistemic risk.

### Source Tiering & Fallback
Domains are mapped to trust tiers via config heuristics (suffix match + overrides). When LLM synthesis isn’t available, a deterministic scoring algorithm weights tiers and applies bias penalties, ensuring structure and consistency.

### Observability & Metrics
- Structured JSON logs (`event`, `duration_ms`, `error`).
- Metrics (investigations count, cache hits/misses, hit ratio).
- Optional tracing spans (local) ready for later OpenTelemetry exporter hookup.

### Resilience Patterns
- Timeouts wrap each stage.
- Deterministic fallback verdict builder.
- Caching (TTL+LRU) reduces external dependency pressure.

## 🛠️ Tech Stack
-   **Framework**: Streamlit (Python)
-   **AI Core**: Google Gemini 1.5 Pro
-   **Search**: DuckDuckGo Search & BeautifulSoup4
-   **Visualization**: Plotly Graph Objects
-   **Utilities**: FPDF (Reports), gTTS (Audio)

## 🔍 Benchmarks (Snapshot)
Clean summary: `evaluation/benchmarks_results_clean.json`

Sample (fallback mode without API key): pass rate 20% (1/5 queries matched expected range due to neutral fallback scoring). Provide `GEMINI_API_KEY` to unlock semantic scoring and higher fidelity verdicts.

## 🚀 Installation

1.  **Clone the repository**
    ```bash
    git clone https://github.com/yourusername/veritas-ai.git
    cd veritas-ai
    ```

2.  **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set up API Key**
    -   Create a `.env` file or enter your key in the UI sidebar.
    ```env
    GEMINI_API_KEY=your_api_key_here
    ```

4.  **Run the Application (UI)**
    ```bash
    python -m streamlit run Home.py
    ```

## 🧪 Testing & Evaluation
Run full suite:
```powershell
python -m pytest -q
```
Run benchmarks (UTF-8 enforced for Windows redirection):
```powershell
python -Xutf8 evaluation/runner.py > evaluation\results_snapshot.json
```
Inspect clean summary:
```powershell
type evaluation\benchmarks_results_clean.json
```

## 📦 Deployment
### Docker (local)
```powershell
# (Requires Docker installed locally)
docker build -t veritas:latest .
docker run -p 8000:8000 veritas:latest
```
Backend available at: `http://localhost:8000/docs`

### Cloud Run (Google Cloud)
PowerShell helper script: `deploy_cloud_run.ps1`
```powershell
./deploy_cloud_run.ps1 -ProjectId YOUR_GCP_PROJECT -ServiceName veritas-api -Region us-central1
```
Ensure `GEMINI_API_KEY` is set as a Cloud Run environment variable.

## 🔐 Reproducibility
Exact environment snapshot: `requirements-freeze.txt`
To refresh:
```powershell
pip freeze > requirements-freeze.txt
```
All core runtime dependencies pinned in `requirements.txt` (consider locking to exact versions before final submission).

## 📊 Metrics (Examples)
- `investigations_total`
- `cache_hits`, `cache_misses`, `cache_hit_ratio`
- Average stage latency (detective vs skeptic vs judge)
Future: export to Prometheus or OpenTelemetry backend.

## 📁 Artifacts & Specifications
| File | Purpose |
|------|---------|
| [`PRD.md`](./PRD.md) | **Veritas 2.0 Product Requirements**: Architecture, agents, math scoring equations, and output schemas |
| [`ROADMAP.md`](./ROADMAP.md) | **Master Transformation Roadmap**: Phases 1–7 to achieve a 10/10 research project |
| [`DECISIONS.md`](./DECISIONS.md) | **Architectural Decisions Log**: Historical trade-offs, live constraints, and post-mortems |
| [`docs/LIFTMATE_ARCHITECTURAL_LESSONS.md`](./docs/LIFTMATE_ARCHITECTURAL_LESSONS.md) | Production agentic patterns and anti-hallucination lessons from `strava-trainer` |
| `KAGGLE_WRITEUP_OUTLINE.md` | Full draft submission narrative |
| `evaluation/benchmarks_results_clean.json` | Benchmark summary |
| `docs/SCREENSHOTS.md` | Screenshot capture plan |
| `docs/SUBMISSION_CHECKLIST.md` | Final packaging checklist |
| `CITATION.cff` | Academic citation metadata |
| `CHANGELOG.md` | Version history |

## 🧪 Fallback Behavior
If Gemini API key missing or model call fails: a deterministic verdict JSON is produced (neutral truth score baseline + tier-weighted adjustments). Guarantees structure for downstream tooling.

## 🧠 Memory
Combines session aggregation and long-term JSON store with similarity matching (SequenceMatcher) to provide prior context on related claims.

## 📄 License, Citation & Version
Licensed under MIT (`LICENSE`). If you use this work academically, cite using `CITATION.cff`.
Versioning details in `CHANGELOG.md`; current release: **v1.0.0**.

## ✅ Submission Checklist Pointer
See `docs/SUBMISSION_CHECKLIST.md` for final pre-submission tasks.

## 🤝 Contributing
Open to improvements: add better bias axis calculations, integrate embeddings, or wire tracing exporter. Please open an issue first for major changes.

## 📄 License
MIT License. Built for the Kaggle Agents Intensive.
