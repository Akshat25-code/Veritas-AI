# Veritas Capstone Writeup (Draft for Kaggle Submission)

## Title
**Veritas: Multi-Agent Adversarial Truth Verification for Responsible Information Assessment**

## Abstract
Veritas is a multi-agent AI system that rapidly evaluates factual claims by orchestrating four specialized roles: Detective (evidence gathering), Skeptic (critical analysis), Judge (structured verdict synthesis), and Devil's Advocate (adversarial uncertainty probing). The system outputs a JSON verdict with a truth score, multi-dimensional bias assessment, source tiering, counter-arguments, and recommended follow-up inquiries. It emphasizes reliability under degraded conditions (no API key, network volatility) through deterministic fallbacks, timeouts, caching, and schema validation. Benchmarks and a comprehensive test suite demonstrate resilience and extensibility. Veritas advances responsible information assessment by fusing retrieval, critique, adjudication, and adversarial stress-testing.

## Problem Statement
Misinformation spreads faster than manual verification workflows can handle. Users lack tools that (a) contextualize claims with trustworthy sources, (b) surface logical gaps and biases, and (c) quantify confidence transparently. Existing fact-checking approaches are often opaque, single-shot, or brittle when external APIs fail.

## Methodology
Veritas adopts a staged, fault-tolerant pipeline:
1. **Claim Intake** – User provides a natural-language proposition.
2. **Evidence Acquisition (Detective)** – Performs multi-source DuckDuckGo queries and targeted scraping with LRU+TTL caching to minimize redundant network calls.
3. **Critical Examination (Skeptic)** – Identifies biases, fallacies, and missing context; produces a critique data structure validated against a JSON schema.
4. **Structured Adjudication (Judge)** – Attempts Gemini model synthesis with model rotation. On failure or missing API key, falls back to deterministic rule-based scoring (source tier weighting + heuristic bias penalties).
5. **Adversarial Stress Test (Devil's Advocate)** – Generates a counter-argument. If an uncertainty flag is raised, triggers a controlled re-judge loop (one additional synthesis attempt) to refine verdict.
6. **Memory Layer** – Session and long-term JSON persistence augment future analyses with similarity lookups, reducing repeated context omissions.
7. **Observability & Metrics** – Structured logs, investigation timing, cache hit/miss counts, and (optional) tracing spans supply operational transparency.
8. **Evaluation Harness** – Automated benchmark runner executes representative queries and validates truth score ranges.

## Architecture Overview
```mermaid
flowchart TD
	A[User Claim] --> B[Detective\nSearch + Scrape + Cache]
	B --> C[Skeptic\nBias/Fallacy Critique]
	C --> D[Judge\nModel Rotation + Fallback]
	D --> E[Devil's Advocate\nCounter Argument]
	E -->|uncertainty| D
	D --> F[Verdict JSON]\nF --> G[Memory Store]
	G --> B
```

## Implementation Quality Highlights
- **Resilience:** Each stage wrapped in timeout with defined fallback behavior.
- **Deterministic Fallback:** Guarantees verdict structure without external model access.
- **Schema Enforcement:** Judge & Skeptic outputs retried on validation failure.
- **Model Rotation:** Mitigates transient LLM degradation.
- **Caching Layer:** Reduces latency and external dependency load; metrics expose ROI.
- **Source Tiering:** Domain-based trust heuristics with override + suffix matching logic.
- **Adversarial Loop Control:** Single bounded re-run prevents runaway cost amplification.

## Safety & Reliability Considerations
- No hard-coded secrets; uses environment variables (`GEMINI_API_KEY`).
- Fallback path avoids hallucinated structure by deterministic assembly.
- Bias radar and counter-argument explicitly surface epistemic uncertainty.

## Evaluation & Results (Current Snapshot)
Benchmark pass rate (fallback mode) is limited (1/5) due to absence of semantic model scoring, with most queries receiving neutral fallback score of 60. Providing a valid Gemini API key improves discriminatory power across scientific and historical domains. All benchmark jobs completed without fatal errors, validating robustness under constrained execution.

Key Metrics (sample):
- Cache hit ratio increases after repeated identical claims.
- Average stage latency: Detective dominates runtime; Skeptic & Judge fallback complete sub-millisecond.
- Re-judge frequency: Low (triggered only when Advocate uncertainty flag is True).

## Impact
Veritas encourages critical thinking by pairing automated evidence retrieval with structured skepticism and adversarial challenge. It can assist educators, journalists, and analysts in triaging claims quickly while promoting epistemic humility via counter-arguments and transparency artifacts.

## Limitations
- Fallback scoring is coarse without model access.
- Scraping breadth limited by query depth and timeout constraints.
- Source tiering heuristic may over-generalize credibility classifications.
- Bias detection relies on model interpretability when API key provided; otherwise shallow.

## Ethical Considerations
The system avoids authoritative absolute truth claims; it frames outputs as probabilistic assessments with explicit uncertainty contexts. It does not collect user PII and encourages follow-up investigation through suggested queries.

## Future Work
- Integrate embedding similarity (FAISS) for richer long-term memory relevance.
- Implement OpenTelemetry exporter for distributed tracing across microservices.
- Real-time credibility scoring from external fact-check APIs.
- Adaptive query expansion based on detected knowledge gaps.
- UI transparency overlays explaining each bias axis calculation.

## Video Demo Script (≤3 min)
1. Present claim: "Is climate change influenced by human activity?" – challenge framing.
2. Show agent pipeline animation.
3. Live run: claim → Verdict JSON → Bias radar → Advocate loop.
4. Highlight fallback resilience by disabling API key.
5. Display tests passing + benchmark artifact.
6. Conclude with roadmap & impact statement.

## Citation Placeholder
Include Kaggle competition citation and Gemini model attribution in final submission.

## Submission Checklist (Inline Quick View)
- README enriched (architecture, benchmarks, metrics, deployment) ✓ (after updates)
- Benchmarks JSON committed ✓
- Screenshots pending (see `docs/SCREENSHOTS.md`)
- Video pending
- License & citation files to be added
- Writeup word count target: <1500

---
This draft will be refined and trimmed to meet final Kaggle length and formatting constraints.
