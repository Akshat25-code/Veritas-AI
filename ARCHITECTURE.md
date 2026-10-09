# 🏛️ Veritas Universal Epistemic Architecture (v3.0)

> **"Truth is not a binary flag; it is a probability distribution over grounded evidence."**

---

## 1. Executive Architectural Overview

Veritas is a publication-grade, universal multi-agent epistemic truth engine. Unlike conventional RAG systems that query a single search engine and rely on a single LLM to guess an answer, Veritas decouples truth verification into a **Two-Tier Operational Engine** supported by a **Cloud BaaS Layer** and a **Multi-Provider BYOK Gateway**.

```
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                   CLIENT LAYER (Browser / Mobile)                                      │
│  - Conversational Mode 1 (Fast Chat + Citations)    - Serious Mode 2 (Deep 5-Agent Council Dossier)    │
│  - Multi-Provider BYOK Key Vault (Client-Side)     - 10/10 Glassmorphic Dark UI (ui-ux-pro-max)       │
└───────────────────────────────────────────────────┬────────────────────────────────────────────────────┘
                                                    │ HTTPS / WSS / REST
                                                    ▼
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                       VERITAS API & ROUTING GATEWAY                                    │
│  - Fast Mode Dispatcher (3 Agents)                  - Deep Mode Council Dispatcher (5 Agents)          │
│  - Generation Capability Gatekeeper                 - Epistemic Evidential Synthesizer ($0–100\%$)     │
└──────────────────┬────────────────────────────────┬──────────────────────────────────┬─────────────────┘
                   │                                │                                  │
                   ▼                                ▼                                  ▼
┌──────────────────────────────┐ ┌──────────────────────────────────────┐ ┌──────────────────────────────┐
│  CLOUD BaaS LAYER (Firebase) │ │  MULTI-PROVIDER LLM ABSTRACTION      │ │  GROUNDED KNOWLEDGE SOURCES  │
│  - 1-Click Google OAuth Auth │ │  - Google Gemini (2.5 Flash / Pro)   │ │  - Canonical Scripture DB    │
│  - Firestore Dossier Library │ │  - OpenAI (GPT-4o, o3-mini)          │ │  - PubMed / NCBI Biomedical  │
│  - User Profiles & Settings  │ │  - Anthropic Claude (3.5 / 3.7 Sonnet│ │  - arXiv & Semantic Scholar  │
│  - Public Share Links        │ │  - Moonshot Kimi / DeepSeek / Groq   │ │  - Official Gov & News Feeds │
└──────────────────────────────┘ └──────────────────────────────────────┘ └──────────────────────────────┘
```

---

## 2. The Two-Mode Operational Engine

Veritas solves the tension between **conversational responsiveness** and **exhaustive investigative rigor** through two explicit operational modes:

```mermaid
stateDiagram-v2
    [*] --> InputQuery
    InputQuery --> ModeSelection
    
    state ModeSelection {
        [*] --> CheckMode
        CheckMode --> NormalMode: Fast Conversational Request
        CheckMode --> SeriousMode: Deep Epistemic Dossier Request
    }

    state NormalMode {
        [*] --> FastRetriever: Parallel Search
        FastRetriever --> FactAuditor: Verify Statements
        FactAuditor --> ChatResponder: Formulate Reply + Source Pills
        ChatResponder --> [*]
    }

    state SeriousMode {
        [*] --> CanonicalHunter: Extract Original Manuscripts / Verses
        [*] --> LinguisticAuditor: Analyze Sanskrit Roots & Etymology
        [*] --> ContextAnchor: Establish Era, Audience & Timeline
        [*] --> MythDebunker: Scan WhatsApp Forwards, Fakes & Deepfakes
        [*] --> ConsensusSynthesizer: Aggregate Classical Acharyas / Peer Consensus
        CanonicalHunter --> EvidentialMatrix
        LinguisticAuditor --> EvidentialMatrix
        ContextAnchor --> EvidentialMatrix
        MythDebunker --> EvidentialMatrix
        ConsensusSynthesizer --> EvidentialMatrix
        EvidentialMatrix --> FormalDossier: Bayesian Synthesis ($0-100\%$)
        FormalDossier --> [*]
    }

    NormalMode --> SeriousMode: User clicks 'Escalate to Serious Mode'
    SeriousMode --> CloudArchive: Auto-Save to Firestore Library
    NormalMode --> CloudArchive: Auto-Save to User Chat History
```

---

## 3. C4 Architecture Specification

### Level 1: System Context Diagram
```
                     ┌────────────────────────────────────────────────────────┐
                     │                         USER                           │
                     │  (Citizen, Scholar, Researcher, Student, Journalist)  │
                     └───────────────────────────┬────────────────────────────┘
                                                 │
                                                 │ Uses Veritas Web App
                                                 ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                      VERITAS TRUTH SYSTEM BOUNDARY                                      │
│                                                                                                         │
│  ┌─────────────────────────┐     JSON / REST      ┌──────────────────────────────────────────────────┐  │
│  │   Modern Web Client     │ ───────────────────> │        Veritas Intelligence Orchestrator         │  │
│  │  (Next.js / Streamlit)  │                      │   - Mode 1: Fast Conversational Engine           │  │
│  │  - Auth & Profile View  │ <─────────────────── │   - Mode 2: Universal 5-Agent Council            │  │
│  │  - Chat Studio View     │       Telemetry      │   - Evidential Mathematical Synthesizer          │  │
│  │  - Deep Dossier View    │                      │   - Generation Gatekeeper Engine                 │  │
│  └─────────────────────────┘                      └────────────────────────┬─────────────────────────┘  │
│                                                                            │                            │
└────────────────────────────────────────────────────────────────────────────┼────────────────────────────┘
                                                                             │
                         ┌───────────────────────────────────────────────────┼────────────────────────────┐
                         │                                                   │                            │
                         ▼                                                   ▼                            ▼
          ┌──────────────────────────────┐                    ┌───────────────────────────┐ ┌───────────────────────────┐
          │  Cloud BaaS (Firebase)       │                    │ Multi-Provider LLM APIs   │ │ Primary Evidence Sources  │
          │  - Google 1-Click Auth       │                    │ - Google Gemini 2.5       │ │ - Sacred Scripture DBs    │
          │  - Firestore Dossier Library │                    │ - OpenAI GPT-4o           │ │ - PubMed, arXiv, S2 APIs  │
          │  - User Settings & Vault     │                    │ - Anthropic Claude 3.5    │ │ - Gazette & Legal Portals │
          │  - Cloud Storage (PDFs)      │                    │ - Moonshot Kimi / DeepSeek│ │ - Fact-Check Registries   │
          └──────────────────────────────┘                    └───────────────────────────┘ └───────────────────────────┘
```

---

### Level 2: Container Diagram (Internal Component Decoupling)

```
┌────────────────────────────────────────────────────────────────────────────────────────────────┐
│                               VERITAS INTERNAL SYSTEM CONTAINERS                               │
│                                                                                                │
│  ┌──────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ 1. PRESENTATION CONTAINER (UI/UX Layer)                                                   │  │
│  │    - Glassmorphic Theme Engine (ui-ux-pro-max: Dark Obsidian, Neon Accents, Blur)        │  │
│  │    - Interactive Mode Switcher (Normal Chat vs. Serious Investigation)                    │  │
│  │    - Interactive Source Drawers & Verification Citation Badges                           │  │
│  │    - High-Precision SVG Gauge ($0–100\%$) and Bias Radar Visualizers                      │  │
│  └───────────────────────────────────────────────┬──────────────────────────────────────────┘  │
│                                                  │ API Calls with Session Bearer & Client Key  │
│                                                  ▼                                             │
│  ┌──────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ 2. BYOK GATEWAY & GENERATION GATEKEEPER                                                   │  │
│  │    - Multi-Provider Adapter (OpenAI / Claude / Gemini / Kimi / DeepSeek)                 │  │
│  │    - Minimum Capability Filter: Blocks Sub-Standard LLMs (e.g. GPT-3.5, Claude 2)        │  │
│  │    - Rate-Limiting, Model Rotation & Session Memory Insulation                            │  │
│  └───────────────────────────────────────────────┬──────────────────────────────────────────┘  │
│                                                  │ Validated Provider Client                   │
│                                                  ▼                                             │
│  ┌──────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ 3. AGENT ORCHESTRATION PIPELINE                                                           │  │
│  │    ├─ Mode 1 (3-Agent Team): Fast Source Retriever + Fact Auditor + Conversationalist    │  │
│  │    └─ Mode 2 (5-Agent Council):                                                          │  │
│  │         1. Canonical Source Hunter (Exact Sanskrit Shlokas, Legal Gazettes, Papers)      │  │
│  │         2. Linguistic & Translation Auditor (Sanskrit Dhatu, Etymology, Semantic Shift)  │  │
│  │         3. Historical Context Anchor (Timeline, Audience, Anachronism Prevention)        │  │
│  │         4. Myth & Fake Quote Debunker (WhatsApp Forwards, Interpolations, Deepfakes)     │  │
│  │         5. Epistemic Consensus Synthesizer (Classical Acharyas & Independent Consensus)  │  │
│  └───────────────────────────────────────────────┬──────────────────────────────────────────┘  │
│                                                  │ Evidentiary Outputs                         │
│                                                  ▼                                             │
│  ┌──────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ 4. MATHEMATICAL SYNTHESIS ENGINE                                                          │  │
│  │    - Dempster-Shafer & Bayesian Evidence Combination                                     │  │
│  │    - Continuous Truth Score Calculation: $T \in [0, 100]$                                 │  │
│  │    - Epistemic Uncertainty Quantification: $U = 100 - C$                                  │  │
│  │    - Credibility Tier Weighting Hierarchy ($S=1.00, A=0.85, B=0.70, C=0.50, D=0.25, F=0.05$)│
│  └──────────────────────────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Multi-Provider BYOK & Generation Gatekeeper

Veritas eliminates vendor lock-in and protects epistemic integrity through a strict capability gate:

```mermaid
flowchart LR
    UserInput[User Enters API Key] --> Identify[Identify Provider: OpenAI / Anthropic / Google / Kimi]
    Identify --> Probe[Send Live Test Probe to /models]
    Probe --> ValidKey{Key Valid?}
    ValidKey -- No --> RejectKey[❌ Invalid Key Error]
    ValidKey -- Yes --> EvalGen{Meets Minimum Generation Requirement?}
    EvalGen -- No --> BlockWeak[⛔ Blocked: Model Too Weak for Multi-Agent Epistemic Reasoning]
    EvalGen -- Yes --> Register[✅ Registered: Vault Session Active]

    subgraph Allowed Models
    M1[Google Gemini 2.5 Pro / Flash]
    M2[OpenAI GPT-4o / o1 / o3-mini]
    M3[Anthropic Claude 3.5 / 3.7 Sonnet]
    M4[Moonshot Kimi k1.5 / latest]
    M5[DeepSeek Reasoner / Chat]
    end

    subgraph Disallowed Models
    D1[GPT-3.5-turbo]
    D2[Claude 2 / Instant]
    D3[Gemini 1.0 Pro]
    D4[Llama-2-7B]
    end
```

---

## 5. Mathematical Epistemic Synthesis Engine

Truth is calculated strictly via mathematical combination of weighted evidence propositions ($P_1, P_2, \dots, P_k$).

### 1. Source Credibility Weight Vector
$$W(s) = \begin{cases}
1.00 & s \in \text{Tier S (Peer-Reviewed, Canonical Vedic/Shastric Editions)} \\
0.85 & s \in \text{Tier A (Official Gazettes, Major University Presses)} \\
0.70 & s \in \text{Tier B (Reputable Journalism, Institutional Reports)} \\
0.50 & s \in \text{Tier C (General Web, Commercial Documentation)} \\
0.25 & s \in \text{Tier D (Unvetted Blogs, Self-Published Medium)} \\
0.05 & s \in \text{Tier F (Disinformation Blacklist, Known Propaganda)}
\end{cases}$$

### 2. Bayesian Proposition Stance Fusion
For any proposition $p$, each agent $a_j \in \{1, \dots, 5\}$ assigns a stance $S_{j} \in \{-1 \text{ (Refute)}, 0 \text{ (Neutral)}, +1 \text{ (Support)}\}$ with confidence $c_{j} \in [0, 1]$.

The aggregated belief mass $m(p)$ is computed as:
$$m(p) = \frac{\sum_{j=1}^{5} W(s_j) \cdot c_j \cdot S_j}{\sum_{j=1}^{5} W(s_j) \cdot c_j}$$

### 3. Continuous Truth Score & Epistemic Uncertainty
$$\text{Truth Score } T = 50 \cdot (m(p) + 1) \in [0, 100]$$
$$\text{Confidence } C = \min\left(100, \sum_{j=1}^{5} W(s_j) \cdot c_j \cdot 20\right)$$
$$\text{Epistemic Uncertainty } U = 100 - C$$

---

## 6. Cloud BaaS Architecture (Firebase Google Ecosystem)

To ensure zero hosting costs and leverage the user's existing Google Pro credentials:

1. **Authentication**:
   - Native Google 1-Click OAuth via Firebase Client SDK.
   - Persistent JWT sessions cached in browser local storage.
2. **Cloud Database (Firestore)**:
   - Collection `/users/{uid}/profile`: Profile stats, preferred AI provider, encrypted key vault.
   - Collection `/users/{uid}/chats`: Chat threads for Mode 1.
   - Collection `/users/{uid}/dossiers`: Full multi-agent investigations for Mode 2.
   - Collection `/public_dossiers/{dossier_id}`: Read-only public share links for debunking forwards.
3. **Security Rules**:
   - Read/write access strictly scoped to `request.auth.uid == resource.data.uid`.
   - Public dossiers are globally readable but immutable once published.

---

## 7. Security, Privacy & Integrity Boundary

```
┌────────────────────────────────────────────────────────────────────────┐
│                      VERITAS PRIVACY GUARANTEES                        │
├────────────────────────────────────────────────────────────────────────┤
│ 1. Zero Server-Side Key Persistence: Keys reside strictly in memory/   │
│    client vault. Never committed to git or stored in plain backend log.│
│ 2. Audit Trail Immutability: Every citation includes raw URL, verse   │
│    hash, or DOI so claims can be audited independently by any human.   │
│ 3. Scriptural Safeguards: Shlokas are fetched from accredited editions │
│    (e.g., Gita Press, Bhandarkar Oriental Institute) to prevent        │
│    internet mistranslations and digital interpolations.                │
└────────────────────────────────────────────────────────────────────────┘
```
