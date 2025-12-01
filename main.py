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

# Sidebar controls
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Gemini API Key", type="password", placeholder="Paste or use environment")
    default_q = "Is the Earth flat?"
    query = st.text_area("Enter a claim or question", default_q, height=90)
    stage_timeout = st.slider("Max seconds per stage", min_value=5, max_value=60, value=25, step=5)
    colA, colB = st.columns(2)
    run_btn = colA.button("Run Investigation")
    bench_btn = colB.button("Run Benchmarks")
    env_key = os.getenv("GEMINI_API_KEY")
    if not api_key and env_key:
        st.caption("Using GEMINI_API_KEY from environment.")

    with st.expander("📊 Quick Metrics", expanded=False):
        m = get_metrics()
        st.metric("Total Investigations", m.get("total_investigations", 0))
        st.metric("Avg Truth Score", m.get("avg_truth_score", 0))
        st.caption(f"Last updated: {m.get('last_updated', 'n/a')}")

# Main layout with tabs
tabs = st.tabs(["Overview", "Verdict", "Sources", "Devil's Advocate", "Related", "Metrics"])

# Initial overview content
with tabs[0]:
    st.info("Enter a claim and click 'Run Investigation' to begin. You'll see the verdict, evidence, counter‑arguments, related past investigations, and metrics.")

if run_btn:
    # Orchestration with progress indicators
    with st.status("Running investigation…", expanded=True) as status:
        st.write("Detective: searching & scraping…")
        orch = Orchestrator()
        try:
            out = orch.run(query, api_key=api_key or env_key, stage_timeout=stage_timeout)
            status.update(label="Completed", state="complete")
        except Exception as e:
            status.update(label="Failed", state="error")
            st.error(f"Pipeline failed: {e}")
            st.text(traceback.format_exc())
            out = None

    # Verdict Tab
    with tabs[1]:
        st.subheader("Verdict")
        if out is None:
            st.info("No output due to pipeline failure.")
        else:
            try:
                verdict = json.loads(out["verdict_json"]) if isinstance(out["verdict_json"], str) else out["verdict_json"]
                st.markdown(verdict.get("verdict", ""))
                score = verdict.get("truth_score", 50)
                bias = verdict.get("bias_radar", {"political":0, "emotional":0, "corporate":0})
                col1, col2 = st.columns(2)
                with col1:
                    st.plotly_chart(Visualizer.plot_truth_meter(score))
                with col2:
                    st.plotly_chart(Visualizer.plot_bias_radar(bias))

                # Detailed evidence list
                evidence = verdict.get("evidence", [])
                if evidence:
                    st.markdown("---")
                    st.subheader("Evidence")
                    for ev in evidence:
                        name = ev.get("name", "Source")
                        url = ev.get("url", "")
                        summary = ev.get("summary", "")
                        stance = ev.get("stance", "neutral")
                        badge = {
                            "supports": "🟢 supports",
                            "refutes": "🔴 refutes",
                            "neutral": "🟡 neutral",
                        }.get(stance, stance)
                        if url:
                            st.markdown(f"- [{name}]({url}): {summary} — {badge}")
                        else:
                            st.markdown(f"- {name}: {summary} — {badge}")

                # Artifacts
                pdf_path = ReportGenerator.create_pdf(query, verdict.get("verdict",""), score, verdict.get("sources_tier", []))
                with open(pdf_path, "rb") as f:
                    st.download_button("Download Report (PDF)", data=f.read(), file_name="veritas_report.pdf")
                audio_path = VoiceEngine.generate_audio(verdict.get("eli5",""))
                if audio_path:
                    st.audio(audio_path)
            except Exception as e:
                st.warning(f"Unable to parse verdict JSON: {e}")
                if out:
                    st.write(out.get("verdict_json"))

    # Sources Tab
    with tabs[2]:
        st.subheader("Sources & Evidence")
        if out:
            st.markdown(out.get("detective_report", "No report."))
        else:
            st.caption("No report available.")

    # Devil's Advocate Tab
    with tabs[3]:
        st.subheader("😈 Devil's Advocate")
        if out:
            adv = out.get("advocate")
            if isinstance(adv, dict):
                st.markdown(adv.get("counter_argument", "No counter-argument."))
                st.caption(f"Uncertainty flagged: {adv.get('uncertainty_flag', False)} | Reason: {adv.get('reason', 'n/a')}")
            else:
                st.caption("No advocate output available.")
        else:
            st.caption("No advocate output due to failure.")

    # Related Tab
    with tabs[4]:
        st.subheader("🗂️ Related Past Investigations")
        if out:
            related = out.get("related", [])
            if related:
                for r in related:
                    st.markdown(f"- {r.get('query','(unknown)')} — Truth Score: {r.get('truth_score','?')}")
            else:
                st.caption("No related items yet.")
        else:
            st.caption("No related items.")

    # Metrics Tab
    with tabs[5]:
        st.subheader("📈 Metrics")
        m = get_metrics()
        st.metric("Total Investigations", m.get("total_investigations", 0))
        st.metric("Avg Truth Score", m.get("avg_truth_score", 0))

if bench_btn:
    from evaluation.runner import run_benchmarks
    results = run_benchmarks()
    with tabs[0]:
        st.subheader("Benchmark Results")
        st.json(results)

