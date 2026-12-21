"""
Tattvya AI Design System & Theme Manager — 10/10 Glassmorphic Edition.
Implements Deep Obsidian Dark Mode + Scholarly Light Mode with:
hero header, segmented mode switcher, deliberation stepper,
cards, pills, responsive grid, focus states, reduced-motion, print.
"""

from __future__ import annotations


class ThemeManager:
    @staticmethod
    def get_theme_css(theme_mode: str = "dark") -> str:
        is_dark = (theme_mode or "dark").lower() == "dark"

        if is_dark:
            bg_base = "#090D16"
            bg_surface = "rgba(16, 24, 39, 0.78)"
            bg_elevated = "#1E293B"
            bg_hero_from = "#0B1226"
            bg_hero_to = "#131B36"
            border_subtle = "rgba(99, 102, 241, 0.22)"
            border_focus = "#6366F1"
            text_primary = "#F8FAFC"
            text_secondary = "#94A3B8"
            accent_truth = "#10B981"
            accent_cyan = "#06B6D4"
            accent_amber = "#F59E0B"
            accent_refute = "#EF4444"
            accent_violet = "#8B5CF6"
            card_shadow = "0 8px 32px 0 rgba(0, 0, 0, 0.45)"
            glass_blur = "16px"
            input_bg = "#1E293B"
            skeleton = "rgba(148,163,184,0.12)"
        else:
            bg_base = "#F8FAFC"
            bg_surface = "#FFFFFF"
            bg_elevated = "#F1F5F9"
            bg_hero_from = "#EEF2FF"
            bg_hero_to = "#ECFDF5"
            border_subtle = "#CBD5E1"
            border_focus = "#1E40AF"
            text_primary = "#0F172A"
            text_secondary = "#475569"
            accent_truth = "#059669"
            accent_cyan = "#0284C7"
            accent_amber = "#D97706"
            accent_refute = "#DC2626"
            accent_violet = "#7C3AED"
            card_shadow = "0 4px 12px rgba(0, 0, 0, 0.06)"
            glass_blur = "0px"
            input_bg = "#F1F5F9"
            skeleton = "#E2E8F0"

        return f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Outfit:wght@500;600;700;800&family=Noto+Sans+Devanagari:wght@400;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

            :root {{
                --bg-base: {bg_base};
                --bg-surface: {bg_surface};
                --bg-elevated: {bg_elevated};
                --border-subtle: {border_subtle};
                --border-focus: {border_focus};
                --text-primary: {text_primary};
                --text-secondary: {text_secondary};
                --accent-truth: {accent_truth};
                --accent-cyan: {accent_cyan};
                --accent-amber: {accent_amber};
                --accent-refute: {accent_refute};
                --accent-violet: {accent_violet};
            }}

            html, body, [class*="css"], .stApp {{
                font-family: 'Inter', -apple-system, sans-serif !important;
                background-color: var(--bg-base) !important;
                color: var(--text-primary) !important;
            }}
            h1, h2, h3, h4 {{
                font-family: 'Outfit', sans-serif !important;
                color: var(--text-primary) !important;
                letter-spacing: -0.02em;
            }}
            a {{ color: var(--accent-cyan); }}
            a:focus-visible, button:focus-visible, input:focus-visible, textarea:focus-visible {{
                outline: 2px solid var(--border-focus) !important;
                outline-offset: 2px;
            }}

            .main .block-container {{
                max-width: 1280px;
                padding-top: 1rem;
                padding-bottom: 3rem;
            }}

            /* ---------- HERO HEADER ---------- */
            .veritas-hero {{
                background: linear-gradient(135deg, {bg_hero_from}, {bg_hero_to});
                border: 1px solid var(--border-subtle);
                border-radius: 16px;
                padding: 20px 24px;
                margin-bottom: 16px;
                box-shadow: {card_shadow};
            }}
            .veritas-hero h1 {{
                margin: 0 0 4px 0 !important;
                font-size: 28px !important;
                font-weight: 800 !important;
            }}
            .veritas-hero p {{
                margin: 0;
                color: var(--text-secondary);
                font-size: 14px;
            }}
            .veritas-stats {{
                display: flex; gap: 10px; flex-wrap: wrap; margin-top: 12px;
            }}
            .veritas-stat {{
                background: var(--bg-elevated);
                border: 1px solid var(--border-subtle);
                border-radius: 10px;
                padding: 8px 12px;
                font-size: 12px;
                color: var(--text-secondary);
            }}
            .veritas-stat b {{ color: var(--text-primary); }}

            /* ---------- SEGMENTED MODE SWITCHER ---------- */
            .mode-switch {{
                display: flex; gap: 8px; flex-wrap: wrap; margin: 12px 0 4px 0;
            }}
            .mode-switch .stButton>button {{
                border-radius: 9999px !important;
                padding: 6px 14px !important;
            }}
            .mode-active-note {{
                font-size: 12px; color: var(--text-secondary); margin-bottom: 8px;
            }}

            /* ---------- CARDS ---------- */
            .veritas-card {{
                background: var(--bg-surface) !important;
                backdrop-filter: blur({glass_blur});
                -webkit-backdrop-filter: blur({glass_blur});
                border: 1px solid var(--border-subtle) !important;
                border-radius: 12px;
                padding: 1.25rem 1.5rem;
                box-shadow: {card_shadow};
                transition: border-color 200ms ease, transform 200ms ease;
                margin-bottom: 1rem;
            }}
            .veritas-card:hover {{ border-color: var(--border-focus) !important; }}
            .veritas-header {{
                display: flex; align-items: center; justify-content: space-between;
                padding: 0.75rem 1.25rem;
                background: var(--bg-surface);
                border: 1px solid var(--border-subtle);
                border-radius: 14px;
                margin-bottom: 1.25rem;
            }}
            .profile-pill {{
                display: inline-flex; align-items: center; gap: 8px;
                padding: 4px 12px;
                background: var(--bg-elevated);
                border: 1px solid var(--border-subtle);
                border-radius: 9999px;
                font-size: 13px; font-weight: 500;
            }}
            .tier-tag {{
                background: rgba(16, 185, 129, 0.2);
                color: var(--accent-truth);
                border-radius: 4px; padding: 2px 6px;
                font-size: 11px; font-weight: 600;
            }}

            /* ---------- VERDICT PILLS ---------- */
            .verdict-pill {{
                display: inline-flex; align-items: center; gap: 6px;
                border-radius: 9999px; padding: 4px 12px;
                font-size: 12px; font-weight: 700;
                border: 1px solid transparent;
            }}
            .verdict-true {{ background: rgba(16,185,129,0.15); color: var(--accent-truth); border-color: var(--accent-truth); }}
            .verdict-false {{ background: rgba(239,68,68,0.12); color: var(--accent-refute); border-color: var(--accent-refute); }}
            .verdict-nuance {{ background: rgba(245,158,11,0.14); color: var(--accent-amber); border-color: var(--accent-amber); }}
            .verdict-void {{ background: rgba(139,92,246,0.14); color: var(--accent-violet); border-color: var(--accent-violet); }}

            .citation-pill {{
                display: inline-flex; align-items: center; gap: 5px;
                background: rgba(16, 185, 129, 0.12);
                color: var(--accent-truth);
                border: 1px solid rgba(16, 185, 129, 0.35);
                padding: 3px 10px; border-radius: 9999px;
                font-size: 12px; font-weight: 600;
                cursor: pointer; text-decoration: none;
                transition: all 150ms ease;
            }}
            .citation-pill:hover {{ background: rgba(16, 185, 129, 0.25); transform: translateY(-1px); }}

            .scripture-verse {{
                font-family: 'Noto Sans Devanagari', sans-serif !important;
                font-size: 17px; line-height: 1.8;
                color: #FCD34D;
                background: rgba(245, 158, 11, 0.08);
                border-left: 3px solid #F59E0B;
                padding: 10px 14px; border-radius: 6px; margin: 8px 0;
            }}

            /* ---------- DELIBERATION STEPPER ---------- */
            .theater-step {{
                display: flex; align-items: center; gap: 10px;
                padding: 8px 0; border-bottom: 1px dashed var(--border-subtle);
                font-size: 13px; color: var(--text-secondary);
            }}
            .theater-step:last-child {{ border-bottom: none; }}
            .step-dot {{
                width: 26px; height: 26px; border-radius: 50%;
                display: inline-flex; align-items: center; justify-content: center;
                font-size: 13px; font-weight: 700; flex-shrink: 0;
                background: var(--bg-elevated);
                border: 1px solid var(--border-subtle);
            }}
            .step-done {{ background: rgba(16,185,129,0.18); border-color: var(--accent-truth); }}
            .pulse {{
                animation: veritas-pulse 1.6s ease-in-out infinite;
            }}
            @keyframes veritas-pulse {{
                0% {{ box-shadow: 0 0 0 0 rgba(99,102,241,0.45); }}
                70% {{ box-shadow: 0 0 0 10px rgba(99,102,241,0); }}
                100% {{ box-shadow: 0 0 0 0 rgba(99,102,241,0); }}
            }}
            .skeleton {{
                background: {skeleton};
                border-radius: 8px;
                animation: veritas-shimmer 1.4s linear infinite;
                background-image: linear-gradient(90deg, transparent, rgba(255,255,255,0.25), transparent);
                background-size: 200% 100%;
            }}
            @keyframes veritas-shimmer {{
                0% {{ background-position: 200% 0; }}
                100% {{ background-position: -200% 0; }}
            }}

            /* ---------- WIDGETS ---------- */
            .stTextInput>div>div>input, .stTextArea>div>div>textarea {{
                background-color: {input_bg} !important;
                color: var(--text-primary) !important;
                border: 1px solid var(--border-subtle) !important;
                border-radius: 8px !important;
            }}
            .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {{
                border-color: var(--border-focus) !important;
                box-shadow: 0 0 0 1px var(--border-focus) !important;
            }}
            .stButton>button {{
                background-color: #6366F1 !important;
                color: #FFFFFF !important;
                border: none !important;
                border-radius: 8px !important;
                font-weight: 600 !important;
                transition: all 180ms ease !important;
            }}
            .stButton>button:hover {{
                background-color: #4F46E5 !important;
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35) !important;
            }}
            .btn-escalate {{
                display: inline-flex; align-items: center; gap: 8px;
                background: linear-gradient(135deg, #06B6D4, #6366F1);
                color: #FFFFFF; font-weight: 600;
                border-radius: 8px; padding: 8px 16px;
                cursor: pointer; text-decoration: none;
            }}
            .veritas-footer {{
                margin-top: 28px; padding-top: 14px;
                border-top: 1px solid var(--border-subtle);
                font-size: 12px; color: var(--text-secondary);
                display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap;
            }}

            /* ---------- RESPONSIVE ---------- */
            @media (max-width: 900px) {{
                .veritas-hero h1 {{ font-size: 22px !important; }}
                .main .block-container {{ padding-left: 1rem; padding-right: 1rem; }}
            }}

            /* ---------- REDUCED MOTION + PRINT ---------- */
            @media (prefers-reduced-motion: reduce) {{
                .pulse, .skeleton {{ animation: none !important; }}
                * {{ transition: none !important; }}
            }}
            @media print {{
                .stSidebar, .stButton, .mode-switch {{ display: none !important; }}
                .veritas-hero, .veritas-card {{ box-shadow: none !important; }}
            }}
        </style>
        """

    @staticmethod
    def apply_theme(theme_name: str = "Tattvya AI Pro", theme_mode: str = "dark") -> str:
        return ThemeManager.get_theme_css(theme_mode)

    @staticmethod
    def verdict_pill_class(verdict: str, score: float) -> str:
        v = (verdict or "").upper()
        if "VOID" in v or "UNCONFIRMED" in v:
            return "verdict-pill verdict-void"
        if score >= 70 or "VERIFIED" in v or "TRUE" in v:
            return "verdict-pill verdict-true"
        if score <= 30 or "REFUT" in v or "FALSE" in v or "FABRICATION" in v:
            return "verdict-pill verdict-false"
        return "verdict-pill verdict-nuance"
