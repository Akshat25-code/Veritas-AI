import streamlit as st
from utils.styles import ThemeManager

# Page Config
st.set_page_config(
    page_title="Veritas",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Apply Theme
st.markdown(ThemeManager.apply_theme("Veritas Pro"), unsafe_allow_html=True)

# Hero Section
st.markdown("""
<div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 60vh; text-align: center;">
    <h1 style="font-size: 64px; margin-bottom: 10px; letter-spacing: -2px;">VERITAS</h1>
    <p style="font-size: 20px; color: #888; max-width: 600px; line-height: 1.6;">
        The autonomous intelligence engine for truth verification.
        <br>Deep Search • Bias Analysis • Critical Reasoning
    </p>
    <div style="margin-top: 30px;">
    </div>
</div>
""", unsafe_allow_html=True)

# Centered Button (Streamlit buttons can't be inside HTML divs easily, so we use columns)
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("Launch Application →", use_container_width=True):
        st.switch_page("pages/1_Veritas_App.py")

# Footer
st.markdown("""
<div style="position: fixed; bottom: 20px; width: 100%; text-align: center; color: #333; font-size: 12px;">
    Veritas v3.0 • Built for Kaggle Agents Intensive
</div>
""", unsafe_allow_html=True)
