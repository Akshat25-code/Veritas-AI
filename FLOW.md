# 🔄 Veritas Process & Sequence Flows (FLOW.md)

> **Lifecycle, Sequence Diagrams, and State Transitions**

---

## 1. End-to-End User Journey

```mermaid
journey
    title Veritas User Journey
    section Authentication & Setup
      Visit Veritas Web App: 5: User
      1-Click Google Sign-In: 5: User, Firebase
      Enter AI Key (OpenAI / Gemini / Claude): 4: User
      Key Gatekeeper Validates Capabilities: 5: Veritas
    section Mode 1: Conversational Chat
      Ask question or paste viral claim: 5: User
      Micro-Agents fetch sources & audit: 5: Veritas
      Read conversational reply with citations: 5: User
      Click citation to view Source Drawer: 5: User
    section Mode 2: Serious Escalation
      Click 'Escalate to Serious Mode': 5: User
      5-Agent Universal Council activates: 5: Veritas
      Watch live multi-agent deliberation: 5: User
      Inspect 5-Agent Consensus Matrix: 5: User
      Download publication-grade PDF: 5: User
      Share public verification link: 5: User
```

---

## 2. Sequence Flow: Mode 1 (Fast Conversational Chatbot)

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Chat UI (ui-ux-pro-max)
    participant Orch as Fast Mode Orchestrator
    participant Ret as 1. Fast Source Retriever
    participant Aud as 2. Real-Time Fact Auditor
    participant Res as 3. Chat Responder
    participant DB as Firestore Cloud DB

    User->>UI: Types claim: "Does Gita 2.47 guarantee results?"
    UI->>Orch: POST /api/chat (prompt, session_key)
    
    par Parallel Retrieval
        Orch->>Ret: Search canonical scriptures & translations
    and Parallel History Lookup
        Orch->>DB: Fetch recent user context
    end

    Ret-->>Orch: Returns Gita 2.47 original Sanskrit + Gita Press translation
    Orch->>Aud: Audit user claim against retrieved source
    Aud-->>Orch: Flags contradiction: "Gita explicitly refutes entitlement to results"
    Orch->>Res: Synthesize friendly response + inline citation tags
    Res-->>Orch: Formatted Markdown with [Source 1] pills
    
    par Return to User
        Orch-->>UI: Stream response to Chat Window
    and Background Archive
        Orch->>DB: Save chat message & citations to user history
    end

    User->>UI: Clicks [Source 1] pill
    UI->>UI: Opens slide-out Source Drawer with Sanskrit verse & translation
```

---

## 3. Sequence Flow: Escalation from Mode 1 to Mode 2

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Chat UI
    participant Council as Universal 5-Agent Council
    participant Math as Evidential Math Engine
    participant PDF as PDF Dossier Generator
    participant DB as Firestore Cloud DB

    User->>UI: Clicks "🔬 Escalate to Serious Mode"
    UI->>UI: Transition view to Deliberation Theater
    UI->>Council: POST /api/council/investigate (claim, context)

    par 5 Universal Agents Deliberate
        Council->>Council: Agent 1: Canonical Source Hunter (extract manuscripts)
        Council->>Council: Agent 2: Linguistic Auditor (root etymology & translation)
        Council->>Council: Agent 3: Historical Anchor (era, timeline, circumstances)
        Council->>Council: Agent 4: Myth Debunker (WhatsApp forwards, fakes)
        Council->>Council: Agent 5: Consensus Judge (Acharyas & academic consensus)
    end

    Council->>Math: Pass weighted evidence & confidence vectors
    Math-->>Council: Truth Score (98.4%), Confidence (96%), Uncertainty (4%)
    
    Council->>PDF: Generate formal publication PDF dossier
    PDF-->>Council: Generated report.pdf
    
    Council->>DB: Save permanent investigation dossier with unique share_id
    Council-->>UI: Full Dossier (Consensus Matrix, Source Badges, PDF download link)
    
    UI->>User: Renders 10/10 Glassmorphic Truth Dossier with SVG meters
```

---

## 4. Sequence Flow: BYOK Key Validation & Capability Gatekeeper

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Vault as UI Key Vault
    participant Gate as Generation Gatekeeper
    participant Provider as AI Provider API (OpenAI/Anthropic/Google/Kimi)

    User->>Vault: Enters API Key & Selects Provider
    Vault->>Gate: Validate(provider, api_key)
    Gate->>Provider: GET /v1/models (Bearer api_key)
    
    alt Invalid Key or Network Error
        Provider-->>Gate: 401 Unauthorized / Connection Failed
        Gate-->>Vault: ❌ "Invalid API Key. Please verify key credentials."
    else Valid Key
        Provider-->>Gate: 200 OK + List of available models
        Gate->>Gate: Check if models include modern frontier class (GPT-4o, Claude 3.5, Gemini 2.0+, Kimi k1.5)
        
        alt Only Obsolete Models (e.g. GPT-3.5-turbo, Claude 2, Gemini 1.0)
            Gate-->>Vault: ⛔ "Model generation too low. Veritas requires modern reasoning models."
        else Frontier Models Available
            Gate-->>Vault: ✅ "Key Validated. Active: [Provider] (Frontier Reasoning Enabled)"
            Vault->>Vault: Store in encrypted browser session
        end
    end
```
