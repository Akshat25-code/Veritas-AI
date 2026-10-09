# 📋 Product Requirements Document (PRD) — Veritas v3.0

> **Universal Multi-Agent Epistemic Truth Engine**

---

## 1. Executive Summary & Vision

Veritas transforms the chaotic, misinformation-ridden digital landscape into an auditable, verifiable knowledge ecosystem. Unlike standard chatbots that confidently hallucinate, Veritas provides **verifiable truth grounding** across two distinct operational modes:
1. **Mode 1 (Conversational Fact-Checking Chatbot)**: Fast, fluid interactive dialogue where **every single fact includes verified primary citations**.
2. **Mode 2 (Serious Deep-Dive Dossier)**: A rigorous 5-agent universal council that dissects sacred scriptures, geopolitical disputes, local news, and scientific assertions with mathematical Bayesian precision.

---

## 2. Target User Personas

| Persona | Needs & Goals | Core Usage |
| :--- | :--- | :--- |
| **Dharmic & Cultural Scholar** | Needs exact Sanskrit verse citations (Adhyaya/Shloka), original roots (*Dhatu*), and classical commentary context without internet mistranslations. | Uses Mode 2 to audit contested shlokas, WhatsApp forwards, and philosophical questions. |
| **Journalist / Fact-Checker** | Needs fast, reliable verification of political statements, viral claims, and policy statistics with primary sources. | Uses Mode 1 for interactive queries, escalates controversial claims to Mode 2 for shareable public dossiers. |
| **Everyday Citizen / Student** | Wants to chat naturally, ask questions, and immediately know whether a viral WhatsApp/social media claim is true, partial, or fake. | Uses Mode 1 for daily chat, clicks source pills to verify claims independently. |
| **Academic / Researcher** | Needs peer-reviewed papers (PubMed, arXiv, DOI citations), objective bias analysis, and mathematical uncertainty scores. | Uses Mode 2 for automated literature review and claims deconstruction. |

---

## 3. Supported Domains

Veritas is not confined to one subject matter. The engine natively supports:
- 🕉️ **Sacred Scriptures & Cultural Heritage**: *Vedas, Upanishads, Bhagavad Gita, Puranas, Ramayana, Mahabharata, Buddhist Canon, Jain Agamas, Sikh Gurmat*.
- 🏛️ **Politics & Geopolitics**: Parliamentary bills, official gazettes, election speeches, diplomatic treaties, voting records.
- 🌍 **Regional & Local News**: State policies, local community disputes, colloquial dialect translations, state gazettes.
- 🔬 **Science & Medicine**: Clinical trials, peer-reviewed biomedical papers (PubMed), preprints (arXiv), physics/math theorems.
- 📊 **Economics & Finance**: Inflation data, GDP numbers, corporate filings, budget claims.
- 📱 **Digital Media & Social Trends**: Twitter/X rumors, viral TikToks, manipulated images, forged quotes.

---

## 4. Functional Requirements

### FR-1: Mode 1 — Conversational Fact-Checking Chatbot
- **FR-1.1**: Fluid multi-turn chat interface with memory of previous context.
- **FR-1.2**: 3 background micro-agents (Source Retriever, Fact Auditor, Chat Responder) executing in $< 3.5$ seconds.
- **FR-1.3**: **Mandatory Source Grounding**: Every factual assertion must be tagged with a clickable source pill displaying the exact publication, scripture verse, or article link.
- **FR-1.4**: Interactive **Source Drawer**: Clicking any source pill opens a side drawer with original quotes, translation, and verification badge.
- **FR-1.5**: **"Escalate to Serious Mode" Button**: A one-click button under every response to trigger the deep 5-agent council.

### FR-2: Mode 2 — Serious Deep-Dive Mode (5-Agent Council)
- **FR-2.1**: **5 Universal Council Agents**:
  1. *Canonical Source & Manuscript Hunter*
  2. *Linguistic & Translation Auditor*
  3. *Historical & Chronological Context Anchor*
  4. *Myth, Fabrication & Fake Quote Debunker*
  5. *Epistemic Consensus Synthesizer*
- **FR-2.2**: **Mathematical Truth Score ($0–100\%$)** and Epistemic Uncertainty Score ($U = 100 - C$).
- **FR-2.3**: **5-Agent Consensus Matrix**: Visual breakdown showing each agent's individual stance, confidence, and identified risks.
- **FR-2.4**: **Devil's Advocate**: Adversarial critique probing counter-arguments and potential edge cases.
- **FR-2.5**: **Publication-Grade PDF Export**: One-click generation of high-resolution investigation dossiers.

### FR-3: Multi-Provider BYOK & Capability Gatekeeper
- **FR-3.1**: Multi-provider support: Google Gemini, OpenAI GPT-4o, Anthropic Claude 3.5/3.7, Moonshot Kimi, DeepSeek, Groq.
- **FR-3.2**: **Minimum-Generation Gatekeeper**: Validates API keys against provider `/models` endpoints and strictly blocks sub-standard models (e.g. GPT-3.5, Claude 2, Gemini 1.0).
- **FR-3.3**: Zero Server Persistence: Keys reside strictly in client browser session or private user vault.

### FR-4: BaaS (Cloud Backend Layer)
- **FR-4.1**: 1-Click Google Sign-In (Firebase Auth) + Email/Password + Instant Guest Mode.
- **FR-4.2**: User Profile management with personal investigation stats (claims checked, average accuracy).
- **FR-4.3**: Personal Cloud Dossier Library (Firestore) with full-text search, domain filters, and favorites.
- **FR-4.4**: Public Shareable Dossier Links with embeddable HTML Truth Badges.

---

## 5. Non-Functional Requirements (NFRs)

| Metric | Target Specification |
| :--- | :--- |
| **Response Latency (Mode 1)** | Under 3.5 seconds for conversational verification responses. |
| **Response Latency (Mode 2)** | Under 25 seconds for exhaustive 5-agent deliberation and dossier synthesis. |
| **Security & Privacy** | Zero hardcoded server API keys. TLS 1.3 encryption in transit. Row-level access control in cloud DB. |
| **Source Transparency** | $100\%$ of facts must cite an accredited source or explicitly display an `EVIDENTIARY_VOID` notice. |
| **Reliability & Uptime** | $99.9\%$ uptime supported by Cloudflare Pages edge network and Firebase serverless infrastructure. |

---

## 6. Success Metrics & KPIs
1. **Verification Precision**: Zero fabricated citations (zero hallucinated chapter/verses or fake academic DOIs).
2. **Escalation Engagement**: $> 20\%$ of users utilizing the "Escalate to Serious Mode" for complex queries.
3. **Auditability**: $> 85\%$ of users inspecting source drawer citations before sharing results.
