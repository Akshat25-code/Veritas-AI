import streamlit as st
import os
import time
import json
from agents.detective import DetectiveAgent
from agents.skeptic import SkepticAgent
from agents.judge import JudgeAgent
from utils.memory import Memory
from utils.styles import ThemeManager
from utils.visuals import Visualizer

# Page Config
st.set_page_config(
    page_title="Veritas App",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- SIDEBAR & CONFIG ---
with st.sidebar:
    st.markdown("### Veritas Pro")
    
    # Theme (Hidden/Fixed)
    st.markdown(ThemeManager.apply_theme("Veritas Pro"), unsafe_allow_html=True)
    
    st.markdown("---")
    from utils.byok import mask_key, validate_gemini_key, save_key_to_env, get_active_byok

    if "byok_key" not in st.session_state:
        st.session_state.byok_key = os.getenv("GEMINI_API_KEY", "")

    st.markdown("#### 🔑 Bring Your Own Key (BYOK)")
    key_input = st.text_input("Gemini API Key", value=st.session_state.byok_key, type="password", placeholder="AIzaSy...")

    col_v, col_s = st.columns(2)
    if col_v.button("Validate Key", key="btn_val_app"):
        ok, msg, _ = validate_gemini_key(key_input)
        if ok:
            st.session_state.byok_key = key_input
            st.success("✅ Key valid!")
        else:
            st.error(f"❌ {msg}")

    if col_s.button("Save .env", key="btn_save_app"):
        if key_input:
            save_key_to_env(key_input)
            st.session_state.byok_key = key_input
            st.success("💾 Saved!")

    effective_key, key_src = get_active_byok(key_input or st.session_state.byok_key)
    if effective_key:
        st.caption(f"🟢 Active: `{mask_key(effective_key)}` ({key_src})")
    else:
        st.caption("⚪ Offline Deterministic Mode")
    
    st.markdown("---")
    st.caption("SYSTEM STATUS")
    detective_status = st.empty()
    skeptic_status = st.empty()
    judge_status = st.empty()
    
    def update_status(agent_name, status):
        color_class = "status-waiting"
        if status == "working": color_class = "status-working"
        if status == "done": color_class = "status-done"
        if status == "error": color_class = "status-error"
        
        container = None
        if agent_name == "Detective": container = detective_status
        if agent_name == "Skeptic": container = skeptic_status
        if agent_name == "Judge": container = judge_status
        
        if container:
            container.markdown(f"""
            <div style="display: flex; align-items: center; margin-bottom: 5px;">
                <span class="status-indicator {color_class}"></span>
                <span style="font-size: 12px; color: #888;">{agent_name}</span>
            </div>
            """, unsafe_allow_html=True)

    update_status("Detective", "waiting")
    update_status("Skeptic", "waiting")
    update_status("Judge", "waiting")

    st.markdown("---")
    if st.button("New Session"):
        st.session_state.messages = []
        st.session_state.memory = Memory()
        st.rerun()
    
    if st.button("← Exit"):
        st.switch_page("Home.py")

# --- MAIN APP ---

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({
        "role": "assistant", 
        "content": "Ready. Enter a claim to verify."
    })

# Initialize Memory
if "memory" not in st.session_state:
    st.session_state.memory = Memory()

# Display Chat History
st.title("Investigation")

for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="user-msg">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="ai-msg">{msg["content"]}</div>', unsafe_allow_html=True)

# User Input
if prompt := st.chat_input("Search..."):
    # 1. Show User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.markdown(f'<div class="user-msg">{prompt}</div>', unsafe_allow_html=True)

    # 2. Run Agents
    with st.chat_message("assistant"): # Use standard container for loading state
        message_placeholder = st.empty()
        
        try:
            update_status("Detective", "working")
            message_placeholder.markdown("Deconstructing & Grounding in Primary Literature...")
            
            from orchestrator import Orchestrator
            orch = Orchestrator()
            out = orch.run(prompt, api_key=effective_key)
                
                update_status("Detective", "done")
                update_status("Skeptic", "done")
                update_status("Judge", "done")
                
                verdict_data = out.get("verdict") or {}
                if isinstance(verdict_data, str):
                    try:
                        verdict_data = json.loads(verdict_data)
                    except Exception:
                        verdict_data = {}
                
                # --- FINAL DISPLAY ---
                message_placeholder.empty()
                
                # Evidentiary Void Banner
                nli_matrix = out.get("nli_matrix", [])
                void_props = [p for p in nli_matrix if p.get("status") == "EVIDENTIARY_VOID"]
                if void_props:
                    st.markdown(Visualizer.render_evidentiary_void_banner(void_props), unsafe_allow_html=True)

                # Final Markdown Output
                st.markdown(f"### Verdict\n{verdict_data.get('verdict', 'No verdict.')}")
                
                # Visuals Container
                with st.container():
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.plotly_chart(Visualizer.plot_truth_meter(verdict_data.get("truth_score", 50)), use_container_width=True)
                    with col2:
                        st.plotly_chart(Visualizer.plot_bias_radar(verdict_data.get("bias_radar", {})), use_container_width=True)

                # Atomic Propositions & NLI
                propositions = out.get("propositions", [])
                if propositions:
                    st.markdown("#### 🔬 Atomic Propositions")
                    nli_map = {item.get("proposition_id"): item for item in nli_matrix}
                    for p in propositions:
                        st.markdown(Visualizer.render_proposition_card(p, nli_map.get(p.get("id"))), unsafe_allow_html=True)

                # Specialists
                specialists = out.get("specialists", [])
                if specialists:
                    with st.expander("🎓 Consulted Domain Specialists"):
                        st.markdown(Visualizer.render_specialist_cards(specialists), unsafe_allow_html=True)

                # Sources
                st.markdown("#### 📚 Grounded Sources")
                for s in verdict_data.get("sources_tier", []):
                    badge = Visualizer.render_source_tier_badge(s.get("tier", "C"))
                    name = s.get("name", "Unknown")
                    url = s.get("url", "")
                    link = f"[{name}]({url})" if url and url != "#" else f"**{name}**"
                    st.markdown(f"{badge} &nbsp; {link}: {s.get('reason', '')}", unsafe_allow_html=True)

                # Actions
                st.markdown("---")
                col_actions = st.columns(4)
                with col_actions[0]:
                    if st.button("Devil's Advocate"):
                        advocate_response = judge.play_devils_advocate(prompt, verdict_data.get("verdict", ""))
                        st.markdown(f"**Counter-Argument:**\n{advocate_response}")
                
                with col_actions[1]:
                    from utils.exporter import ReportGenerator
                    pdf_path = ReportGenerator.create_pdf(prompt, verdict_data.get("verdict", ""), verdict_data.get("truth_score", 0), verdict_data.get("sources_tier", []))
                    with open(pdf_path, "rb") as f:
                        st.download_button("Download PDF", f, "report.pdf")

                with col_actions[2]:
                    if st.button("Listen"):
                        from utils.voice import VoiceEngine
                        audio_path = VoiceEngine.generate_audio(verdict_data.get("verdict", ""))
                        if audio_path: st.audio(audio_path)
                
                with col_actions[3]:
                    with st.expander("Raw Data"):
                        st.markdown(detective_report)

                # Save to history
                st.session_state.messages.append({"role": "assistant", "content": final_html})
                st.session_state.memory.add_interaction(prompt, verdict_data.get("verdict", ""))
                
            except Exception as e:
                st.error(f"Error: {str(e)}")
                update_status("Detective", "error")
                update_status("Skeptic", "error")
                update_status("Judge", "error")
