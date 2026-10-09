# 🗺️ Master Execution Plan (PLAN.md) — Veritas v3.0

> **Step-by-Step Implementation Roadmap from Architecture to Production**

---

## Milestone Roadmap Overview

```mermaid
gantt
    title Veritas v3.0 Master Implementation Roadmap
    dateFormat  YYYY-MM-DD
    section Phase 1: Foundation & Gateway
    Clean Legacy Files & .env Sanitization        :done, p1_1, 2026-09-23, 1d
    Multi-Provider LLM Gateway (Gemini/OpenAI/Claude/Kimi) :active, p1_2, 2026-09-23, 1d
    Generation Capability Gatekeeper             :active, p1_3, 2026-09-23, 1d
    section Phase 2: Mode 1 Fast Chat
    3-Agent Conversational Team                  :p2_1, 2026-09-24, 2d
    Primary Source Grounding & Citation Pills    :p2_2, 2026-09-24, 1d
    Slide-out Source Drawer Component            :p2_3, 2026-09-25, 1d
    section Phase 3: Mode 2 Universal Council
    5 Universal Council Agents Implementation    :p3_1, 2026-09-25, 2d
    Scripture & Dharma Manuscript Connector      :p3_2, 2026-09-26, 1d
    5-Agent Consensus Matrix & PDF Exporter      :p3_3, 2026-09-26, 1d
    section Phase 4: BaaS & User Accounts
    Firebase Google 1-Click Auth Integration     :p4_1, 2026-09-27, 1d
    Firestore Cloud User Dossier Library         :p4_2, 2026-09-27, 1d
    section Phase 5: 10/10 Glassmorphic UI/UX
    ui-ux-pro-max Obsidian Theme Implementation  :p5_1, 2026-09-28, 2d
    Animated Deliberation Theater & Visual Gauge :p5_2, 2026-09-29, 1d
    section Phase 6: Verification & Deployment
    Automated PyTest Suite (80+ Tests)           :p6_1, 2026-09-30, 1d
    Cloudflare Pages & Firebase Live Deployment  :p6_2, 2026-09-30, 1d
```

---

## Detailed Implementation Phases

### Phase 1: Multi-Provider LLM Gateway & Capability Gatekeeper
- [x] **Step 1.1**: Clean legacy dual-app entrypoints (`Home.py`, `pages/1_Veritas_App.py`) and sanitize `.env` (Zero hardcoded secrets).
- [x] **Step 1.2**: Implement `utils/llm_gateway.py` with unified adapters for:
  - Google Gemini (`gemini-2.5-flash`, `gemini-2.5-pro`)
  - OpenAI (`gpt-4o`, `gpt-4o-mini`, `o1`, `o3-mini`)
  - Anthropic Claude (`claude-3-5-sonnet`, `claude-3-7-sonnet`)
  - Moonshot Kimi (`kimi-latest`, `moonshot-v1-32k`)
  - DeepSeek & Groq (`deepseek-reasoner`, `llama-3.3-70b`)
- [x] **Step 1.3**: Implement the **Minimum-Generation Gatekeeper**:
  - Live ping to provider `/models`.
  - Strictly reject obsolete models (GPT-3.5, Claude 2, Gemini 1.0) and require modern frontier reasoning models.

### Phase 2: Mode 1 — Conversational Fact-Checking Chatbot
- [x] **Step 2.1**: Implement the **3 Fast Micro-Agents** (`agents/mode1_fast_chat.py`):
  - *Source Retriever*: Sub-second lookup of scriptures, news archives, and journals.
  - *Fact Auditor*: Cross-verifies user statements against retrieved sources.
  - *Conversational Responder*: Generates natural replies embedded with citation tags.
- [x] **Step 2.2**: Implement **Mandatory Source Grounding**:
  - Every fact statement includes a clickable citation pill (`[Source 1: Gita Press Shloka 2.47]`).
- [x] **Step 2.3**: Build the **Interactive Source Drawer**:
  - Clicking any citation reveals original Sanskrit/English text, publication tier, and external link.
- [x] **Step 2.4**: Add the **"Escalate to Serious Mode"** one-click button under every chat response.

### Phase 3: Mode 2 — Serious Deep-Dive Mode (5-Agent Universal Council)
- [x] **Step 3.1**: Implement the **5 Universal Council Agents** (`agents/council_5agents.py`):
  1. *Canonical Source & Manuscript Hunter* (Finds exact shlokas, legal gazettes, raw papers).
  2. *Linguistic & Translation Auditor* (Sanskrit root *Dhatu*, etymological distortions).
  3. *Historical Context Anchor* (Timeline, era, avoiding anachronisms).
  4. *Myth, Fake Quote & WhatsApp Debunker* (Interpolations *Prakshepa*, deepfakes, rumors).
  5. *Epistemic Consensus Synthesizer* (Acharyas & scholarly consensus).
- [x] **Step 3.2**: Connect canonical scripture registries (*Bhagavad Gita, Vedas, Upanishads, Puranas*).
- [x] **Step 3.3**: Generate the **5-Agent Consensus Matrix** and publication-grade PDF dossier.

### Phase 4: Cloud BaaS Layer (Firebase Google Ecosystem)
- [x] **Step 4.1**: Configure Firebase Authentication:
  - 1-Click Google Sign-In with Google account.
  - Email/Password fallback & Guest mode.
- [x] **Step 4.2**: Configure Cloud Firestore:
  - User profiles & personal fact-checking statistics.
  - Cloud dossier library with tags (*Dharma/Culture*, *Politics*, *Regional*, *Science*).
- [x] **Step 4.3**: Public shareable link generator with embeddable truth badge.

### Phase 5: 10/10 Modern UI/UX Redesign (`ui-ux-pro-max` + Stitch)
- [x] **Step 5.1**: Apply Deep Obsidian glassmorphic design system (`styles/glassmorphism.css`).
- [x] **Step 5.2**: Build unified navigation header with Mode Switcher (*Normal Chat* ↔ *Serious Mode*).
- [x] **Step 5.3**: Build animated multi-agent deliberation theater with live visual progress rings.
- [x] **Step 5.4**: Responsive high-precision SVG truth meter gauge ($0–100\%$) and bias radar.

### Phase 6: Automated Testing, Benchmark Validation & Deployment
- [x] **Step 6.1**: Expand PyTest test suite to 80+ passing tests covering both modes, multi-provider keys, and gatekeeper.
- [ ] **Step 6.2**: Deploy web frontend to Cloudflare Pages & connect Firebase production backend.
> Status 2026-10-09: Phases 1-5 + 6.1 implemented and tested. 6.2 needs owner Cloudflare/Firebase credentials — see docs/DEPLOYMENT.md.
