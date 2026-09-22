# 🗺️ Veritas 2.0: Master Transformation Roadmap (ROADMAP.md)
### Path to a 10/10 Research-Grade Multi-Agent Truth Verification System

---

## Strategic Overview

This roadmap lays out the sequential engineering milestones to transform **Veritas** from a prototype into an authoritative, publication-ready multi-agent research platform. 

It leverages:
1. The **100+ specialized personas in [`agency-agents/`](file:///d:/Project/Hackathon_Project/capstone_project/agency-agents)** for dynamic domain delegation.
2. The **architectural patterns from LiftMate (`strava-trainer`)** (deterministic math, 3-tier self-learning caching, externalized prompts).
3. **Academic primary literature APIs** (arXiv, PubMed, Semantic Scholar) for verifiable citations.
4. **Standard NLP benchmarks** (FEVER, SciFact) for empirical peer-reviewed validation.

---

## Milestone Timeline & Dependencies

```mermaid
gantt
    title Veritas 2.0 Execution Roadmap
    dateFormat  YYYY-MM-DD
    section Phase 1: Core Scaffolding
    Deterministic Evidential Math Engine  :p1_1, 2026-09-17, 3d
    Externalize Prompts to prompts/*.md    :p1_2, after p1_1, 2d
    section Phase 2: Agency Agents Ingestion
    Specialist Registry & Ingestion Engine :p2_1, after p1_2, 3d
    Domain Classifier & Dynamic Router     :p2_2, after p2_1, 3d
    section Phase 3: Deep Multi-Tier Grounding
    arXiv & Semantic Scholar API Clients  :p3_1, after p2_2, 4d
    PubMed / NCBI Bio-Medical Grounding   :p3_2, after p3_1, 3d
    3-Tier Source Credibility Resolver    :p3_3, after p3_2, 2d
    section Phase 4: Proposition Decomposition
    Atomic Proposition Deconstructor      :p4_1, after p3_3, 3d
    NLI Evidence Stance Matrix Classifier :p4_2, after p4_1, 3d
    section Phase 5: Calibration & UI
    Partial Truth & Evidential Void Logic :p5_1, after p4_2, 2d
    Streamlit UI Dossier Overhaul         :p5_2, after p5_1, 3d
    section Phase 6: Academic Benchmark
    FEVER & SciFact Dataset Integration   :p6_1, after p5_2, 4d
    Ablation Studies & Metrics Runner     :p6_2, after p6_1, 3d
    section Phase 7: Publication
    ArXiv Preprint & Final Writeup        :p7_1, after p6_2, 4d
```

---

## Detailed Execution Phases

### Phase 1: Mathematical Rigor & Prompt Externalization
**Objective**: Eliminate hallucinated integers and decouple prompts from Python source code.

- [x] **1.1 Build Evidential Math Engine (`utils/evidential_math.py`)**:
  - Deterministic formula for composite truth score based on evidence tiers ($w_S=1.0, w_A=0.85, w_B=0.7, w_C=0.5, w_D=0.25, w_F=0.05$).
  - Calculate variance and epistemic uncertainty mathematically.
  - Add comprehensive unit tests in `tests/test_evidential_math.py`.
- [x] **1.2 Externalize Prompts (`prompts/*.md`)**:
  - Migrate inline strings out of [`agents/judge.py`](file:///d:/Project/Hackathon_Project/capstone_project/agents/judge.py) and [`agents/skeptic.py`](file:///d:/Project/Hackathon_Project/capstone_project/agents/skeptic.py).
  - Create:
    - `prompts/deconstructor.md`
    - `prompts/judge_synthesis.md`
    - `prompts/skeptic_critique.md`
    - `prompts/devils_advocate.md`
  - Build `utils/prompt_loader.py` with parameter interpolation and unit tests.
- [x] **1.3 Schema Provider Defense**:
  - Audit all JSON schemas in [`schemas/`](file:///d:/Project/Hackathon_Project/capstone_project/schemas/) to ensure zero `additionalProperties` violations against Gemini Developer API.

---

### Phase 2: Dynamic Specialist Swarm (`agency-agents` Integration)
**Objective**: Connect the idle 100+ personas in `agency-agents/` directly to the orchestrator.

- [x] **2.1 Build Specialist Ingestion Engine (`agents/specialist_registry.py`)**:
  - Automatically parse persona markdown files across `agency-agents/academic/`, `agency-agents/specialized/`, `agency-agents/strategy/`, etc.
  - Index personas by capability tags, tools, and expertise keywords (1,443 personas indexed).
- [x] **2.2 Implement Semantic Domain Classifier (`agents/specialist_router.py`)**:
  - Classify input propositions into domain taxonomy (Biomedical, Legal, Historical, Financial, Tech, General).
  - Select the top 2–3 best-matched specialist agents dynamically.
- [x] **2.3 Multi-Agent Cross-Examination Matrix**:
  - Update [`orchestrator.py`](file:///d:/Project/Hackathon_Project/capstone_project/orchestrator.py) to run specialist agents in parallel with timeouts and deterministic fallbacks.
  - Specialist outputs feed directly into the Skeptic critique stage and return payload.

---

### Phase 3: Academic Grounding & Deep Multi-Tier Retrieval
**Objective**: Ground claims in real peer-reviewed scientific papers and authoritative registries rather than simple web search.

- [x] **3.1 Primary Literature Client (`utils/retrieval/academic.py`)**:
  - **arXiv API**: Direct query for physics, computer science, mathematics, quantitative biology.
  - **Semantic Scholar API**: Academic citation counts, abstracts, author h-index, and direct DOI linking.
  - **PubMed / NCBI E-Utilities**: Authoritative peer-reviewed biomedical literature and clinical trials.
- [x] **3.2 Multi-Tier Academic Grounding integrated into Detective (`agents/detective.py`)**:
  - Automatically fetches Tier S/A peer-reviewed literature and appends to detective findings.
- [x] **3.3 3-Tier Source Credibility Resolver (`utils/source_resolver.py`)**:
  - Tier 1: Static JSON seed of accredited institutions (`.gov`, `.edu`, nature, science, reuters).
  - Tier 2: Persistent SQLite cache (`data/domain_credibility.db`).
  - Tier 3: One-time rule auditor classifying unknown domains and persisting to Tier 2 permanently.

---

### Phase 4: Atomic Proposition Decomposition & NLI Evidence Matrix
**Objective**: Dissect complex and misleading claims into atomic statements with explicit logical entailment.

- [x] **4.1 Atomic Proposition Deconstructor (`agents/deconstructor.py`)**:
  - Breaks claims into independent verifiable facts.
  - Examples:
    - Raw: *"The COVID vaccine was developed in 2020 using mRNA and alters human DNA permanently."*
    - $P_1$: *"Vaccine developed in 2020 using mRNA"* $\rightarrow$ [TRUE]
    - $P_2$: *"mRNA alters human DNA permanently"* $\rightarrow$ [FALSE]
- [x] **4.2 Natural Language Inference (NLI) Stance Engine (`agents/nli_classifier.py`)**:
  - Evaluates each evidence snippet against atomic propositions.
  - Outputs structured stance matrix: `SUPPORTS`, `REFUTES`, `NEUTRAL`, or `EVIDENTIARY_VOID`.

---

### Phase 5: Epistemic Uncertainty, Void Detection & UI Overhaul
**Objective**: Present nuanced, partial-truth breakdowns and explicit warnings for unconfirmable claims.

- [x] **5.1 Evidential Void & Confidential Claim Policy**:
  - Detect when evidence only exists on low-trust platforms (YouTube, Reddit, anonymous blogs) without primary confirmation.
  - Output explicit statement: *"X% is verified by primary literature; remaining sub-claim cannot be confirmed due to lack of verifiable empirical evidence."*
- [x] **5.2 Streamlit Dossier UI Overhaul (`main.py` & `utils/visuals.py`)**:
  - **Proposition Breakdown Table**: Individual truth meters and status pills per atomic sub-claim.
  - **Source Trust Badge**: Color-coded badges (Grade S, A, B, C, F) with direct DOI/ArXiv links.
  - **Interactive Evidence Stance Matrix**: Visual view of which papers refute or support each statement.
  - **Asynchronous Progress Streamer**: Step-by-step progress animation displaying active sub-agents in real time.

---

### Phase 6: Academic Benchmarks & Rigorous Evaluation
**Objective**: Provide publication-grade empirical proof that Veritas outperforms single-LLM baselines.

- [x] **6.1 Standard Dataset Ingestion (`evaluation/datasets/`)**:
  - **FEVER**: 100 general Wikipedia claims (Supported, Refuted, NotEnoughInfo).
  - **SciFact**: 100 biomedical claims with scientific abstract evidence.
  - **Climate-FEVER**: 100 nuanced environmental and climate claims.
- [x] **6.2 Automated Benchmark Harness (`evaluation/runner.py`)**:
  - Calculate formal metrics: **Macro-F1**, **Label Accuracy**, **AUROC**, and **Expected Calibration Error (ECE)**.
- [x] **6.3 Ablation Experiments**:
  - Benchmark 3 configurations:
    1. Baseline: Zero-Shot Gemini 1.5 Pro.
    2. Baseline: Single RAG pipeline.
    3. Veritas 2.0: Full Dynamic Multi-Agent Swarm with Specialist Agents.
  - Export clean comparison artifacts to `evaluation/ablation_results.json`.

---

### Phase 7: ArXiv Preprint & Kaggle Grand Prize Package
**Objective**: Package the work into a peer-reviewed research paper and winning submission.

- [x] **7.1 Comprehensive Paper Draft (`docs/RESEARCH_PAPER.md`)**:
  - Abstract, Problem Formulation, Agentic Methodology, Mathematical Proofs, Empirical Results, and Ethical Considerations.
- [x] **7.2 Demonstration Artifacts**:
  - Full research dossier UI with 6 interactive tabs.
  - Multi-part scientific claim deconstruction with PubMed/arXiv DOI citations.
  - Social media rumor identification with evidential void detection.
  - Complete 73+ passing test suite and automated academic evaluation benchmark suite.
