import streamlit as st
import os
import json
from utils.styles import ThemeManager
from utils.visuals import Visualizer
from utils.exporter import ReportGenerator
from utils.voice import VoiceEngine
import traceback
from orchestrator import Orchestrator
from observability.metrics import get_metrics

# Page config and cohesive theme
st.set_page_config(page_title="Veritas", layout="wide")
try:
    st.markdown(ThemeManager.apply_theme("Veritas Pro"), unsafe_allow_html=True)
except Exception:
    st.warning("Theme could not be applied; continuing with default Streamlit theme.")

# Load environment variables from .env if present (optional)
try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass

# Header / Hero
st.markdown("""
<div style='padding: 0.5rem 0 1rem 0;'>
  <h1 style='margin-bottom:0'>⚖️ Veritas</h1>
  <p style='opacity:0.85;margin-top:4px;'>Adversarial truth-finding with multi‑agent reasoning, memory, and metrics.</p>
</div>
""", unsafe_allow_html=True)

# BYOK Session State Initialization
from utils.byok import mask_key, validate_gemini_key, save_key_to_env, get_active_byok

if "byok_key" not in st.session_state:
    st.session_state.byok_key = os.getenv("GEMINI_API_KEY", "")
if "byok_status" not in st.session_state:
    st.session_state.byok_status = None

# Sidebar controls
with st.sidebar:
    st.markdown("### 🔑 Bring Your Own Key (BYOK)")
    st.caption("Enter your personal Gemini API Key for unlimited, unthrottled verifications.")

    key_input = st.text_input(
        "Gemini API Key",
        value=st.session_state.byok_key,
        type="password",
        placeholder="AIzaSy...",
        help="Free or paid Google AI Studio API key. Your key stays local to your machine."
    )

    col_val, col_save = st.columns(2)
    if col_val.button("Validate Key"):
        is_valid, msg, models = validate_gemini_key(key_input)
        if is_valid:
            st.session_state.byok_key = key_input
            st.session_state.byok_status = {"valid": True, "msg": msg, "models": models}
            st.success(f"✅ {msg}")
        else:
            st.session_state.byok_status = {"valid": False, "msg": msg, "models": []}
            st.error(f"❌ {msg}")

    if col_save.button("Save to .env"):
        if key_input:
            save_key_to_env(key_input)
            st.session_state.byok_key = key_input
            st.success("💾 Saved to local .env!")
        else:
            st.warning("Please enter a key first.")

    # Status indicator badge
    effective_key, key_source = get_active_byok(key_input or st.session_state.byok_key)
    if effective_key:
        st.markdown(
            f"""<div style='background:#064e3b; border:1px solid #10b981; border-radius:6px; padding:6px 10px; margin-top:8px; font-size:12px; color:#a7f3d0;'>
            <b>Active Key:</b> <code>{mask_key(effective_key)}</code><br/>
            <span style='font-size:11px; color:#6ee7b7;'>Source: {key_source} &bull; Unlimited Checks</span>
            </div>""",
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            """<div style='background:#27272a; border:1px solid #3f3f46; border-radius:6px; padding:6px 10px; margin-top:8px; font-size:12px; color:#d4d4d8;'>
            <b>Status:</b> Offline Fallback Mode<br/>
            <span style='font-size:11px; color:#a1a1aa;'>Deterministic rules active. Enter key for full AI Swarm.</span>
            </div>""",
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.markdown("### ⚙️ Investigation Parameters")
    default_q = "Is the Earth flat?"
    query = st.text_area("Claim or Question to Verify", default_q, height=90)
    
    col_t1, col_t2 = st.columns(2)
    stage_timeout = col_t1.slider("Timeout / Stage (s)", min_value=5, max_value=90, value=30, step=5)
    execution_mode = col_t2.selectbox("Swarm Engine", ["Full Swarm (10/10)", "Fast Mode"])

    colA, colB = st.columns(2)
    run_btn = colA.button("🚀 Run Investigation", use_container_width=True)
    bench_btn = colB.button("📊 Benchmarks", use_container_width=True)

    with st.expander("📈 Engine Telemetry", expanded=False):
        m = get_metrics()
        st.metric("Total Investigations", m.get("total_investigations", 0))
        st.metric("Avg Truth Score", m.get("avg_truth_score", 0))
        st.caption(f"Last updated: {m.get('last_updated', 'n/a')}")

# Main layout with 6 research-grade tabs
tabs = st.tabs([
    "📑 Dossier & Verdict",
    "🔬 Atomic Propositions & NLI",
    "🎓 Domain Specialist Swarm",
    "📚 Grounded Sources",
    "😈 Devil's Advocate",
    "📊 Telemetry & Benchmarks"
])

# Initial overview content
with tabs[0]:
    st.info("Enter a factual, medical, historical, or complex compound claim and click **'Run Investigation'** to begin. The engine will decompose the statement, query primary academic databases (PubMed, arXiv), consult dynamic domain specialists, and synthesize an evidentially grounded verdict.")

if run_btn:
    # Orchestration with detailed step-by-step progress indicators
    with st.status("Veritas Truth Engine in Execution…", expanded=True) as status:
        st.write("🔬 Deconstructing claim into atomic propositions…")
        st.write("🕵️ Detective: Querying primary literature (arXiv, PubMed, Semantic Scholar) & web…")
        st.write("🎓 Specialist Swarm: Dynamic persona routing from agency-agents…")
        st.write("📐 Natural Language Inference: Building NLI Stance Matrix…")
        st.write("🧐 Skeptic: Adversarial bias and fallacy critique…")
        st.write("⚖️ Judge: Evidential Bayesian synthesis and verdict generation…")
        orch = Orchestrator()
        try:
            effective_timeout = 10.0 if execution_mode == "Fast Mode" else stage_timeout
            out = orch.run(query, api_key=effective_key, stage_timeout=effective_timeout)
            status.update(label="Investigation Completed Successfully", state="complete")
        except Exception as e:
            status.update(label="Investigation Failed", state="error")
            st.error(f"Pipeline failed: {e}")
            st.text(traceback.format_exc())
            out = None

    if out:
        try:
            verdict = json.loads(out["verdict_json"]) if isinstance(out["verdict_json"], str) else (out.get("verdict") or {})
        except Exception:
            verdict = out.get("verdict") or {}

        # 1. Dossier & Verdict Tab
        with tabs[0]:
            st.subheader("⚖️ Formal Investigation Verdict")
            
            # Check for evidentiary void
            nli_matrix = out.get("nli_matrix", [])
            void_props = [p for p in nli_matrix if p.get("status") == "EVIDENTIARY_VOID"]
            if void_props:
                st.markdown(Visualizer.render_evidentiary_void_banner(void_props), unsafe_allow_html=True)

            st.markdown(verdict.get("verdict", "No verdict text produced."))
            score = verdict.get("truth_score", 50)
            bias = verdict.get("bias_radar", {"political": 0, "emotional": 0, "corporate": 0})
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(Visualizer.plot_truth_meter(score), use_container_width=True)
            with col2:
                st.plotly_chart(Visualizer.plot_bias_radar(bias), use_container_width=True)

            if verdict.get("eli5"):
                with st.expander("🧒 ELI5 (Explain Like I'm 5)", expanded=False):
                    st.write(verdict.get("eli5"))

            # Export artifacts
            colA, colB = st.columns(2)
            with colA:
                pdf_path = ReportGenerator.create_pdf(query, verdict.get("verdict", ""), score, verdict.get("sources_tier", []))
                with open(pdf_path, "rb") as f:
                    st.download_button("📥 Download Dossier (PDF)", data=f.read(), file_name="veritas_investigation_dossier.pdf")
            with colB:
                audio_path = VoiceEngine.generate_audio(verdict.get("eli5", ""))
                if audio_path:
                    st.audio(audio_path)

        # 2. Atomic Propositions & NLI Matrix Tab
        with tabs[1]:
            st.subheader("🔬 Atomic Proposition Deconstruction & NLI Matrix")
            st.caption("Complex compound claims are decomposed into independent testable statements evaluated against peer-reviewed and authoritative evidence.")
            propositions = out.get("propositions", [])
            nli_lookup = {item.get("proposition_id"): item for item in nli_matrix}
            
            if propositions:
                for prop in propositions:
                    p_id = prop.get("id")
                    nli_item = nli_lookup.get(p_id)
                    st.markdown(Visualizer.render_proposition_card(prop, nli_item), unsafe_allow_html=True)
            else:
                st.info("No propositions isolated.")

        # 3. Domain Specialist Swarm Tab
        with tabs[2]:
            st.subheader("🎓 Dynamic Domain Specialist Swarm")
            st.caption("Veritas intelligently matches input queries against 1,400+ domain personas in agency-agents/ to evaluate technical validity.")
            specialists = out.get("specialists", [])
            st.markdown(Visualizer.render_specialist_cards(specialists), unsafe_allow_html=True)

        # 4. Academic & Grounded Sources Tab
        with tabs[3]:
            st.subheader("📚 Grounded Sources & Evidence Hierarchy")
            st.caption("Sources are graded according to epistemological rigor: Tier S (Peer-Reviewed) through Tier F (Unvetted).")
            sources_tier = verdict.get("sources_tier", [])
            if sources_tier:
                for s in sources_tier:
                    name = s.get("name", "Source")
                    tier = s.get("tier", "C")
                    reason = s.get("reason", "")
                    url = s.get("url", "")
                    badge_html = Visualizer.render_source_tier_badge(tier)
                    link_md = f"[{name}]({url})" if url and url != "#" else f"**{name}**"
                    st.markdown(f"{badge_html} &nbsp; {link_md} &mdash; *{reason}*", unsafe_allow_html=True)

            st.markdown("---")
            with st.expander("🕵️ Detective's Full Retrieval Report", expanded=False):
                st.markdown(out.get("detective_report", "No report available."))

        # 5. Devil's Advocate Tab
        with tabs[4]:
            st.subheader("😈 Devil's Advocate Adversarial Challenge")
            adv = out.get("advocate")
            if isinstance(adv, dict):
                st.markdown(adv.get("counter_argument", "No counter-argument generated."))
                st.caption(f"Uncertainty Flagged: {adv.get('uncertainty_flag', False)} | Reason: {adv.get('reason', 'n/a')}")
            else:
                st.info("Advocate inactive or no counterpoints flagged.")

        # 6. Telemetry & Benchmarks Tab
        with tabs[5]:
            st.subheader("📊 System Telemetry & Past Investigations")
            m = get_metrics()
            colM1, colM2 = st.columns(2)
            colM1.metric("Total Investigations", m.get("total_investigations", 0))
            colM2.metric("Avg Truth Score", f"{m.get('avg_truth_score', 0):.1f}")
            
            related = out.get("related", [])
            if related:
                st.markdown("#### Similar Prior Inquiries")
                for r in related:
                    st.markdown(f"- **{r.get('query', 'Query')}** (Truth Score: {r.get('truth_score', '?')})")

if bench_btn:
    from evaluation.runner import run_benchmarks
    results = run_benchmarks()
    with tabs[5]:
        st.subheader("Benchmark Suite Results")
        st.json(results)


