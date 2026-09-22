# 📋 Veritas 2.0: Product Requirements Document (PRD)
### Multi-Agent Adversarial Truth Verification & Deep Grounding Engine

---

## 1. Executive Summary & Vision

**Veritas 2.0** is an autonomous multi-agent research engine that assesses the epistemic validity of any empirical proposition. Rather than relying on a single generalist model or naive web scraping, Veritas decomposes input claims into atomic propositions, recruits domain-specialized sub-agents from an extensible persona bank (`agency-agents/`), grounds claims in multi-tiered primary literature (arXiv, PubMed, Semantic Scholar, Reuters, Gov records), and runs an adversarial game-theoretic cross-examination to generate an auditable truth dossier.

### Key Philosophy
1. **Deterministic Evidential Math, LLM Interpretation**: Stance counts, source authority weights, and calibration intervals are calculated via deterministic Python mathematics; LLMs synthesize context and provide linguistic adjudication.
2. **Decomposition Over Generalization**: Complex statements are broken down into atomic sub-claims. Partial truths are never coerced into a binary "True" or "False".
3. **Epistemic Humility**: If evidence is proprietary, confidential, or absent from peer-reviewed/verified records, the engine explicitly reports: *"Unsupported due to evidentiary void"*, eliminating hallucinations.

---

## 2. Target Persona & User Scenarios

| Persona | Core Need | Example Query |
| :--- | :--- | :--- |
| **Academic Researcher / Analyst** | Deep grounding against peer-reviewed literature with direct DOI/ArXiv citations. | *"Does room-temperature superconductivity exist in LK-99 variants?"* |
| **Journalist / Fact-Checker** | Deconstructing complex political/corporate claims with clear provenance. | *"Did the new tax bill increase effective corporate tax rates by 15%?"* |
| **General Public / Learner** | Demystifying sensational viral rumors circulating on social platforms. | *"Does boiling garlic water cure viral pneumonia?"* |

---

## 3. System Architecture & Multi-Agent Swarm

```
                                  VERITAS 2.0 AGENT TOPOLOGY
                                  
                                    ┌───────────────────────┐
                                    │      User Claim       │
                                    └───────────┬───────────┘
                                                │
                                                ▼
                                    ┌───────────────────────┐
                                    │  Triage & Claim       │
                                    │  Deconstructor Agent  │
                                    └───────────┬───────────┘
                                                │
                 ┌──────────────────────────────┼──────────────────────────────┐
                 │ (Atomic Sub-claim 1)         │ (Atomic Sub-claim 2)         │ (Atomic Sub-claim N)
                 ▼                              ▼                              ▼
      ┌─────────────────────┐        ┌─────────────────────┐        ┌─────────────────────┐
      │  Specialist Agent A │        │  Specialist Agent B │        │  Specialist Agent C │
      │ (e.g., Biomedical)  │        │ (e.g., Legal/Gov)   │        │ (e.g., Economist)   │
      └──────────┬──────────┘        └──────────┬──────────┘        └──────────┬──────────┘
                 │                              │                              │
                 └──────────────────────────────┼──────────────────────────────┘
                                                │
                                                ▼
                                    ┌───────────────────────┐
                                    │ Multi-Tier Grounding  │
                                    │ (arXiv, PubMed, APIs) │
                                    └───────────┬───────────┘
                                                │
                                                ▼
                                    ┌───────────────────────┐
                                    │  NLI Evidence Matrix  │
                                    │ (Entails/Refutes/Void)│
                                    └───────────┬───────────┘
                                                │
                                                ▼
                                    ┌───────────────────────┐
                                    │   Skeptic & Devil's   │
                                    │   Advocate Critique   │
                                    └───────────┬───────────┘
                                                │
                                                ▼
                                    ┌───────────────────────┐
                                    │      Judge Agent      │
                                    │  (Synthesis Dossier)  │
                                    └───────────────────────┘
```

### Agent Roles & Specifications

1. **Claim Deconstructor Agent**:
   - Converts natural language inputs into a set of atomic, independently verifiable propositions: $\{P_1, P_2, \dots, P_k\}$.
   - Tags each proposition with its required epistemic domain (e.g., `biomedical`, `astrophysics`, `constitutional_law`, `macroeconomics`).

2. **Specialist Dispatcher & Ingestion Agent**:
   - Dynamically loads and instantiates personas from [`agency-agents/`](file:///d:/Project/Hackathon_Project/capstone_project/agency-agents) based on proposition domain tags.
   - Embeds persona instructions (e.g., `academic-historian.md`, `compliance-auditor.md`, `agentic-identity-trust.md`).

3. **Multi-Tier Retrieval Agent (Deep Grounding)**:
   - Queries verified APIs based on domain:
     - **Biomedical**: PubMed / NCBI E-utilities API.
     - **Physics / CS / Math**: arXiv API & Semantic Scholar API.
     - **General / News**: Tavily / DuckDuckGo / Wikipedia API.
   - Extracts full text snippets, authors, publication dates, and DOIs.

4. **NLI Stance Classifier Agent**:
   - Evaluates evidence passages against each atomic proposition.
   - Labels each relation: $\text{Stance}(P_i, E_j) \in \{\text{SUPPORTS}, \text{REFUTES}, \text{NEUTRAL}, \text{INSUFFICIENT\_INFO}\}$.

5. **Skeptic Agent (Bias & Fallacy Auditor)**:
   - Audits evidence for sampling bias, correlation vs. causation fallacies, cherry-picking, and funding/sponsor conflicts of interest.

6. **Devil's Advocate (Epistemic Stress-Tester)**:
   - Probes the "unknown unknowns": asks what counter-evidence could exist, highlights consensus fragility, and raises an `uncertainty_flag` if consensus is premature.

7. **Judge Agent (Adjudication & Dossier Synthesizer)**:
   - Aggregates sub-claim scores into an overall truth index and outputs the structured dossier.

---

## 4. Evidence Grading & Trust Hierarchy

Every cited source is deterministically categorized into a reliability tier:

| Tier | Source Category | Examples | Weight ($w$) |
| :---: | :--- | :--- | :---: |
| **S** | Peer-reviewed journals, primary data registries, court dockets | Nature, Science, PubMed, arXiv, NASA, NIH, SEC filings | **1.00** |
| **A** | Verified reference encyclopedias, official government agencies | Britannica, WHO, CDC, Stanford Encyclopedia, World Bank | **0.85** |
| **B** | Reputable international wire services & fact-checkers | Reuters, Associated Press, AFP, PolitiFact, Snopes | **0.70** |
| **C** | Mainstream commercial news & established trade publications | NYT, WSJ, BBC, IEEE Spectrum, Bloomberg | **0.50** |
| **D** | Regional press, opinion editorials, unvetted corporate blogs | Medium, Substack, partisan opinion columns | **0.25** |
| **F** | User-generated social media, video platforms, forums | YouTube, TikTok, Reddit, anonymous forums | **0.05** |

---

## 5. Mathematical Evidential Scoring Model

Rather than allowing an LLM to invent an arbitrary truth score, Veritas calculates:

### 1. Atomic Proposition Truth Score ($S(P_i)$)
For each proposition $P_i$ evaluated against evidence pieces $E_1, \dots, E_m$:
$$S(P_i) = \frac{\sum_{j=1}^m w(E_j) \cdot \mathbb{I}(\text{Stance}_{ij} = \text{SUPPORTS}) - \sum_{j=1}^m w(E_j) \cdot \mathbb{I}(\text{Stance}_{ij} = \text{REFUTES})}{\sum_{j=1}^m w(E_j) + \epsilon}$$
Normalized to $[0, 100]$.

### 2. Composite Claim Truth Index
$$T_{\text{composite}} = \sum_{i=1}^k \alpha_i \cdot S(P_i)$$
Where $\alpha_i$ represents the semantic importance weight of sub-claim $i$ ($\sum \alpha_i = 1.0$).

### 3. Epistemic Uncertainty Quantification
$$\sigma_{\text{epistemic}} = 1.0 - \min\left(1.0, \frac{\sum_{j=1}^m w(E_j)}{\text{Coverage Threshold}}\right) + \text{Disagreement Penalty}$$
When $\sigma_{\text{epistemic}} > 0.45$, the output verdict is flagged as **INCONCLUSIVE / EVIDENTIARY VOID**.

---

## 6. Structured Output Contract (Verdict Dossier Schema)

The engine produces an auditable, schema-validated JSON payload:

```json
{
  "investigation_id": "uuid-v4",
  "claim_raw": "Drinking green tea with lemon prevents 90% of COVID-19 transmission.",
  "composite_truth_score": 35,
  "verdict_classification": "PARTIALLY_TRUE_MISLEADING",
  "epistemic_confidence": 92,
  "atomic_propositions": [
    {
      "id": "P1",
      "statement": "Green tea and lemon compounds exhibit antiviral/antioxidant properties in laboratory settings.",
      "status": "VERIFIED_TRUE",
      "truth_score": 95,
      "confidence": 90,
      "assigned_specialist": "Biomedical Specialist (agency-agents/academic)",
      "primary_citations": [
        {
          "tier": "S",
          "title": "Epigallocatechin gallate inhibits viral replication in vitro",
          "doi": "10.1038/s41598-021-98765-4",
          "url": "https://pubmed.ncbi.nlm.nih.gov/12345678"
        }
      ]
    },
    {
      "id": "P2",
      "statement": "Drinking green tea with lemon prevents 90% of COVID-19 transmission in humans.",
      "status": "REFUTED_FALSE",
      "truth_score": 4,
      "confidence": 96,
      "assigned_specialist": "Epidemiology Specialist",
      "primary_citations": [
        {
          "tier": "A",
          "title": "WHO Clinical Guidelines for COVID-19 Prophylaxis",
          "url": "https://who.int/publications/guidelines/covid-19"
        }
      ]
    }
  ],
  "evidentiary_void_notes": "No clinical trials or peer-reviewed epidemiological studies exist supporting the 90% efficacy claim. Public rumors originate from social video channels extrapolating petri-dish studies to human physiology.",
  "bias_radar": {
    "political": 0,
    "emotional": 78,
    "corporate": 22
  },
  "devils_advocate_critique": "While human transmission prevention is debunked, polyphenols in green tea remain actively studied as adjuvant nutraceuticals.",
  "eli5_summary": "Green tea has healthy plant compounds, but drinking it won't stop you from catching COVID-19. That 90% number was made up."
}
```

---

## 7. Functional & Technical Requirements

### FR-1: Domain Specialist Auto-Selection
- The system must inspect the claim and dynamically load at least 2 relevant markdown personas from [`agency-agents/`](file:///d:/Project/Hackathon_Project/capstone_project/agency-agents).

### FR-2: Direct Academic Grounding
- The retrieval engine must directly query scientific index APIs (Semantic Scholar, PubMed, arXiv) and format citations with titles, authors, DOIs, and reliability tiers.

### FR-3: Evidential Void Detection
- If a claim references private emails, rumors, or unconfirmed leaks with no corroborating evidence, the engine must return an explicit `UNCONFIRMED_EVIDENTIARY_VOID` status rather than guessing.

### FR-4: Reliability & Fallback
- The engine must retain its zero-key deterministic fallback and model rotation guarantees (per [`DECISIONS.md`](file:///d:/Project/Hackathon_Project/capstone_project/DECISIONS.md)).
