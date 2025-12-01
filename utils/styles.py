import streamlit as st

class ThemeManager:
    @staticmethod
    def get_themes():
        return ["Veritas Pro"]

    @staticmethod
    def apply_theme(theme_name):
        return """
        <style>
            /* --- GLOBAL RESET & TYPOGRAPHY --- */
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
            
            html, body, [class*="css"] {
                font-family: 'Inter', sans-serif;
            }
            
            .stApp {
                background-color: #050505; /* Deep Black */
                color: #E5E5E5;
            }
            
            h1, h2, h3 {
                color: #FFFFFF;
                font-weight: 700;
                letter-spacing: -0.5px;
            }
            
            /* --- COMPONENTS --- */
            
            /* Buttons */
            .stButton>button {
                background-color: #FFFFFF;
                color: #000000;
                border: 1px solid #FFFFFF;
                border-radius: 6px;
                font-weight: 600;
                padding: 0.5rem 1rem;
                transition: all 0.2s ease;
            }
            .stButton>button:hover {
                background-color: #E5E5E5;
                border-color: #E5E5E5;
                transform: translateY(-1px);
            }
            
            /* Inputs */
            .stTextInput>div>div>input {
                background-color: #111111;
                color: #FFFFFF;
                border: 1px solid #333333;
                border-radius: 6px;
            }
            .stTextInput>div>div>input:focus {
                border-color: #FFFFFF;
                box-shadow: none;
            }
            
            /* Sidebar */
            [data-testid="stSidebar"] {
                background-color: #0A0A0A;
                border-right: 1px solid #222222;
            }
            
            /* Cards / Containers */
            .element-container {
                margin-bottom: 1rem;
            }
            
            /* Custom Classes for App Logic */
            .veritas-card {
                background-color: #111111;
                border: 1px solid #222222;
                border-radius: 8px;
                padding: 1.5rem;
                margin-bottom: 1rem;
            }
            
            .status-indicator {
                display: inline-block;
                width: 8px;
                height: 8px;
                border-radius: 50%;
                margin-right: 8px;
            }
            .status-waiting { background-color: #444; }
            .status-working { background-color: #3B82F6; box-shadow: 0 0 8px #3B82F6; }
            .status-done { background-color: #10B981; }
            .status-error { background-color: #EF4444; }
            
            /* Chat Bubbles (Minimalist) */
            .user-msg {
                background-color: #111111;
                border: 1px solid #222222;
                color: #FFFFFF;
                padding: 1rem;
                border-radius: 8px;
                margin-bottom: 0.5rem;
            }
            .ai-msg {
                background-color: transparent;
                border-left: 2px solid #333;
                color: #E5E5E5;
                padding: 1rem;
                margin-bottom: 1rem;
            }
            
            /* Expander */
            .streamlit-expanderHeader {
                background-color: #111111;
                border-radius: 6px;
            }
        </style>
        """
