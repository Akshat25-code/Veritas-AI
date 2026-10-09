# 🛠️ Veritas Technology Stack Specification (TECHSTACK.md)

> **Complete Infrastructure, Libraries, BaaS, and Multi-LLM Specifications**

---

## 1. Stack Architecture Matrix

| Layer | Primary Technology | Selection Rationale | Alternatives Considered |
| :--- | :--- | :--- | :--- |
| **Frontend & UI** | **Modern Glassmorphic Web App (`ui-ux-pro-max`)** | Rapid iteration, interactive Plotly charts, native Python reactivity, custom CSS glassmorphism, responsive drawers. | Next.js 14 (Supported via FastAPI REST API). |
| **BaaS (Auth & DB)** | **Firebase (Google Cloud)** | **100% Free Spark Tier**, native 1-Click Google Sign-In with Google ID, serverless Firestore document database, zero hosting cost. | Supabase (Great SQL, but requires new 3rd-party account). |
| **Edge Hosting** | **Cloudflare Pages / Firebase Hosting** | Global edge distribution in 300+ cities, 100% free unlimited bandwidth, zero cold starts. | Vercel (Bandwidth limits on free tier). |
| **Multi-Provider LLM Gateway** | **Universal Unified Adapter Layer** | Native support for Google Gemini, OpenAI, Anthropic Claude, Moonshot Kimi, DeepSeek, and Groq without single-vendor lock-in. | LangChain (Heavyweight, slower execution, difficult debugging). |
| **Mathematical Engine** | **Deterministic Bayesian / Evidential Python Engine** | Pure mathematical belief mass aggregation ($0–100\%$), uncertainty quantification ($U=100-C$), zero arbitrary numbers. | Pure LLM scoring (High variance, hallucination risk). |
| **Knowledge Grounding** | **PubMed, arXiv XML, Semantic Scholar, Canonical Scripture Repos** | Real-time primary source APIs without stale vector database embeddings. | Static vector DB (Stale data, high RAM footprint). |
| **Testing & Quality Assurance** | **PyTest + TestSprite MCP** | 73+ passing unit/integration suites, automated regression testing, live API verification. | Manual curl testing. |

---

## 2. Multi-Provider LLM Abstraction Layer

Veritas abstracts all AI providers through a unified interface with capability filtering:

```
                              ┌──────────────────────────────────────────────┐
                              │         Universal LLM Adapter Interface      │
                              │   - generate(prompt, temperature, schema)    │
                              │   - validate_key(key) -> (valid, models)     │
                              └──────────────────────┬───────────────────────┘
                                                     │
             ┌──────────────────────┬────────────────┼──────────────────────┬─────────────────────┐
             ▼                      ▼                ▼                      ▼                     ▼
     ┌──────────────┐       ┌──────────────┐ ┌──────────────┐       ┌──────────────┐      ┌──────────────┐
     │ Google GenAI │       │    OpenAI    │ │  Anthropic   │       │Moonshot Kimi │      │   DeepSeek   │
     │ Gemini 2.5   │       │ GPT-4o / o3  │ │Claude 3.5/3.7│       │  k1.5 / 32k  │      │   Reasoner   │
     └──────────────┘       └──────────────┘ └──────────────┘       └──────────────┘      └──────────────┘
```

### Generation Enforcer Rules
```python
FRONTIER_REASONING_MODELS = {
    "google": ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash", "gemini-1.5-pro"],
    "openai": ["gpt-4o", "gpt-4o-mini", "o1", "o1-mini", "o3-mini"],
    "anthropic": ["claude-3-7-sonnet", "claude-3-5-sonnet", "claude-3-opus"],
    "kimi": ["kimi-latest", "moonshot-v1-32k", "moonshot-v1-128k"],
    "deepseek": ["deepseek-chat", "deepseek-reasoner"]
}

DISALLOWED_OBSOLETE_MODELS = [
    "gpt-3.5-turbo", "gpt-3.5", "text-davinci-003",
    "claude-2", "claude-2.0", "claude-instant-1.2",
    "gemini-1.0-pro", "chat-bison", "text-bison"
]
```

---

## 3. BaaS Specification (Firebase Google Ecosystem)

### Free Quota Overview (Permanently Free Spark Plan):
- **Firebase Authentication**: Unlimited free Google Sign-In & Email/Password accounts.
- **Cloud Firestore**:
  - Storage: **1 GB** (Sufficient for $> 60,000$ detailed fact-check dossiers).
  - Reads: **50,000 / day** free.
  - Writes: **20,000 / day** free.
  - Deletes: **20,000 / day** free.
- **Firebase Hosting**: **10 GB storage**, **360 MB/day transfer** free.

### Cloud Data Schemas:
1. **User Profile Document (`/users/{uid}`)**:
   ```json
   {
     "uid": "google_10928374",
     "email": "user@gmail.com",
     "display_name": "Dr. Sharma",
     "photo_url": "https://...",
     "preferred_provider": "google",
     "preferred_model": "gemini-2.5-flash",
     "stats": {
       "total_checks": 42,
       "avg_truth_score": 78.4,
       "escalated_to_serious": 14
     },
     "created_at": "2026-09-23T01:00:00Z"
   }
   ```

2. **Dossier Document (`/users/{uid}/dossiers/{dossier_id}`)**:
   ```json
   {
     "id": "dos_8372",
     "claim": "Did Krishna say results are guaranteed in Gita 2.47?",
     "mode": "SERIOUS",
     "truth_score": 4.2,
     "confidence": 98.0,
     "consensus": "UNANIMOUS_REFUTATION",
     "canonical_citations": ["BG 2.47 Gita Press"],
     "linguistic_audit": "Misinterpretation of 'Karmanyevadhikaraste'",
     "is_public": true,
     "created_at": "2026-09-23T01:15:00Z"
   }
   ```

---

## 4. UI/UX Design System Specifications (`ui-ux-pro-max`)

- **Palette Tokens**:
  - Background Base: `#090D16` (Deep Obsidian Void)
  - Surface Card: `rgba(18, 26, 43, 0.72)` with `backdrop-filter: blur(16px)`
  - Border Accents: `rgba(99, 102, 241, 0.22)`
  - Verification Truth Green: `#10B981` (Tier S / Verified True)
  - Nuanced Warning Amber: `#F59E0B` (Tier C / Context Needed)
  - False / Refuted Crimson: `#EF4444` (Tier F / Myth Debunked)
  - Electric Cyan: `#06B6D4` (Active AI Swarm Deliberation)
- **Typography Tokens**:
  - Headings: `Outfit`, sans-serif (Geometric, high-authority)
  - Body & Dialogue: `Inter`, sans-serif (Crystal-clear readability)
  - Shlokas & Manuscripts: `Noto Sans Devanagari` & `JetBrains Mono`
