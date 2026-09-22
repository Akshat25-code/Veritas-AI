import plotly.graph_objects as go
import streamlit as st

class Visualizer:
    @staticmethod
    def plot_truth_meter(score):
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = score,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Truth Score", 'font': {'color': '#888', 'size': 14}},
            number = {'font': {'color': 'white'}},
            gauge = {
                'axis': {'range': [None, 100], 'tickcolor': '#333'},
                'bar': {'color': "#3B82F6"}, # Blue
                'steps': [
                    {'range': [0, 100], 'color': "#111"}], # Dark background
                'threshold': {
                    'line': {'color': "white", 'width': 2},
                    'thickness': 0.75,
                    'value': score}}))
        
        fig.update_layout(height=200, margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor='rgba(0,0,0,0)', font={'color': "white", 'family': "Inter"})
        return fig

    @staticmethod
    def plot_bias_radar(bias_data):
        categories = ['Political (R)', 'Emotional', 'Corporate', 'Political (L)']
        
        pol_score = bias_data.get('political', 0)
        pol_right = max(0, pol_score)
        pol_left = max(0, -pol_score)
        
        values = [
            pol_right,
            bias_data.get('emotional', 0),
            bias_data.get('corporate', 0),
            pol_left
        ]
        
        fig = go.Figure(data=go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            line_color='#3B82F6',
            fillcolor='rgba(59, 130, 246, 0.2)'
        ))

        fig.update_layout(
            polar=dict(
                bgcolor='#111',
                radialaxis=dict(visible=True, range=[0, 100], showticklabels=False, linecolor='#333'),
                angularaxis=dict(linecolor='#333', tickcolor='#333')
            ),
            showlegend=False,
            height=250,
            margin=dict(l=40, r=40, t=20, b=20),
            paper_bgcolor='rgba(0,0,0,0)',
            font={'color': "#888", 'family': "Inter"}
        )
        return fig

    @staticmethod
    def render_source_tier_badge(tier: str) -> str:
        """Render an HTML badge for a source tier (S, A, B, C, F)."""
        t = (tier or "C").upper()
        styles = {
            "S": "background: linear-gradient(135deg, #1e1b4b, #312e81); color: #c7d2fe; border: 1px solid #818cf8;",
            "A": "background: #064e3b; color: #a7f3d0; border: 1px solid #10b981;",
            "B": "background: #0c4a6e; color: #bae6fd; border: 1px solid #0284c7;",
            "C": "background: #78350f; color: #fde68a; border: 1px solid #d97706;",
            "F": "background: #4c0519; color: #fecdd3; border: 1px solid #f43f5e;"
        }
        labels = {
            "S": "Tier S (Peer-Reviewed / Primary)",
            "A": "Tier A (Institutional Registry)",
            "B": "Tier B (Major Wire / Investigative)",
            "C": "Tier C (Secondary Media)",
            "F": "Tier F (Unvetted / Social Media)"
        }
        style = styles.get(t, styles["C"])
        label = labels.get(t, f"Tier {t}")
        return f'<span style="display:inline-block; padding:3px 8px; font-size:11px; font-weight:700; border-radius:12px; {style}">{label}</span>'

    @staticmethod
    def render_proposition_card(prop: dict, nli: dict = None) -> str:
        """Render a single atomic proposition card with its NLI stance status."""
        p_id = prop.get("id", "P")
        statement = prop.get("statement", "")
        weight = prop.get("importance_weight", 1.0)
        
        status = (nli.get("status") if nli else "UNKNOWN") or "UNKNOWN"
        conf = nli.get("confidence", 50) if nli else 50
        reason = nli.get("reasoning", "") if nli else ""
        
        status_styles = {
            "VERIFIED_TRUE": ("#064e3b", "#a7f3d0", "#10b981", "✅ VERIFIED TRUE"),
            "REFUTED_FALSE": ("#4c0519", "#fecdd3", "#f43f5e", "❌ REFUTED FALSE"),
            "PARTIALLY_SUPPORTED": ("#0c4a6e", "#bae6fd", "#0284c7", "⚖️ PARTIALLY SUPPORTED"),
            "EVIDENTIARY_VOID": ("#3b0764", "#e9d5ff", "#c084fc", "🌌 EVIDENTIARY VOID")
        }
        bg, text_color, border, pill_text = status_styles.get(status, ("#18181b", "#d4d4d8", "#3f3f46", status))

        return f"""
        <div style="background:#111111; border:1px solid #27272a; border-radius:8px; padding:12px 16px; margin-bottom:10px;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
            <span style="font-weight:700; color:#38bdf8; font-size:12px;">{p_id} &bull; Weight: {weight}</span>
            <span style="background:{bg}; color:{text_color}; border:1px solid {border}; border-radius:12px; padding:2px 10px; font-size:11px; font-weight:700;">
              {pill_text} ({conf}%)
            </span>
          </div>
          <div style="font-size:14px; font-weight:500; color:#ffffff; margin-bottom:6px;">{statement}</div>
          {f'<div style="font-size:12px; color:#a1a1aa;">{reason}</div>' if reason else ''}
        </div>
        """

    @staticmethod
    def render_evidentiary_void_banner(void_props: list) -> str:
        """Render a notice if evidentiary void is detected."""
        if not void_props:
            return ""
        items = "".join([f"<li><b>{p.get('id')}:</b> {p.get('statement')}</li>" for p in void_props])
        return f"""
        <div style="background:linear-gradient(135deg, #2e1065, #1e1b4b); border:1px solid #8b5cf6; border-radius:8px; padding:14px 18px; margin-bottom:16px;">
          <div style="display:flex; align-items:center; margin-bottom:6px;">
            <span style="font-size:18px; margin-right:8px;">🌌</span>
            <span style="font-weight:700; color:#f3e8ff; font-size:14px;">Epistemic Uncertainty: Evidentiary Void Detected</span>
          </div>
          <p style="font-size:13px; color:#ddd6fe; margin:0 0 8px 0;">
            The following sub-claims have no empirical confirmation in peer-reviewed literature or authoritative registries. Conclusions are withheld to prevent epistemological contamination:
          </p>
          <ul style="font-size:12px; color:#e9d5ff; margin:0; padding-left:20px;">
            {items}
          </ul>
        </div>
        """

    @staticmethod
    def render_specialist_cards(specialists: list) -> str:
        """Render domain specialist personas invoked from agency-agents."""
        if not specialists:
            return "<p style='color:#71717a; font-size:13px;'>No domain specialists triggered.</p>"
        cards = []
        for s in specialists:
            name = s.get("specialist_name", "Specialist")
            domain = s.get("domain", "General")
            stance = s.get("recommended_stance", "neutral")
            assessment = s.get("assessment", "")
            stance_color = "#10b981" if stance == "supports" else ("#ef4444" if stance == "refutes" else "#eab308")
            cards.append(f"""
            <div style="background:#18181b; border:1px solid #27272a; border-radius:8px; padding:12px; margin-bottom:8px;">
              <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                <span style="font-weight:700; color:#fafafa; font-size:13px;">🎓 {name}</span>
                <span style="font-size:11px; color:#a1a1aa; background:#27272a; border-radius:4px; padding:1px 6px;">{domain}</span>
              </div>
              <p style="font-size:12px; color:#d4d4d8; margin:0 0 6px 0;">{assessment}</p>
              <div style="font-size:11px; color:{stance_color}; font-weight:600;">Recommended Stance: {stance.upper()}</div>
            </div>
            """)
        return "".join(cards)

