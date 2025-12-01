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
    api_key = st.text_input("API Key", type="password", placeholder="sk-...")
    if not api_key:
        env_key = os.getenv("GEMINI_API_KEY")
        if env_key:
            api_key = env_key
            st.caption("✅ Key active from environment")
    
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
    if not api_key:
        st.error("API Key Required.")
    else:
        with st.chat_message("assistant"): # Use standard container for loading state
            message_placeholder = st.empty()
            
            try:
                # --- STEP 1: DETECTIVE ---
                update_status("Detective", "working")
                message_placeholder.markdown("Searching...")
                
                detective = DetectiveAgent()
                detective_report = detective.run(prompt)
                
                update_status("Detective", "done")
                
                # --- STEP 2: SKEPTIC ---
                update_status("Skeptic", "working")
                message_placeholder.markdown("Analyzing...")
                
                skeptic = SkepticAgent(api_key)
                skeptic_critique = skeptic.run(detective_report)
                
                update_status("Skeptic", "done")
                
                # --- STEP 3: JUDGE ---
                update_status("Judge", "working")
                message_placeholder.markdown("Synthesizing...")
                
                judge = JudgeAgent(api_key)
                json_response = judge.run(prompt, detective_report, skeptic_critique)
                
                try:
                    verdict_data = json.loads(json_response)
                except json.JSONDecodeError:
                    cleaned_json = json_response.replace("```json", "").replace("```", "")
                    verdict_data = json.loads(cleaned_json)
                
                update_status("Judge", "done")
                
                # --- FINAL DISPLAY ---
                message_placeholder.empty()
                
                # Construct the final HTML output
                final_html = f"""
                ### Verdict
                {verdict_data.get("verdict", "No verdict.")}
                """
                st.markdown(final_html)
                
                # Visuals Container
                with st.container():
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.plotly_chart(Visualizer.plot_truth_meter(verdict_data.get("truth_score", 50)), use_container_width=True)
                    with col2:
                        st.plotly_chart(Visualizer.plot_bias_radar(verdict_data.get("bias_radar", {})), use_container_width=True)

                # Sources
                st.markdown("#### Sources")
                for s in verdict_data.get("sources_tier", []):
                    st.markdown(f"- **{s.get('name', 'Unknown')}** ({s.get('tier', '?')}): {s.get('reason', '')}")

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
