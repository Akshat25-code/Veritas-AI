from __future__ import annotations

import plotly.graph_objects as go


_DARK = {"paper": "rgba(0,0,0,0)", "font": "#94A3B8", "grid": "#1E293B", "track": "#1E293B"}
_LIGHT = {"paper": "rgba(0,0,0,0)", "font": "#475569", "grid": "#E2E8F0", "track": "#E2E8F0"}


class Visualizer:
    @staticmethod
    def plot_truth_meter(score, theme: str = "dark"):
        th = _DARK if (theme or "dark") == "dark" else _LIGHT
        color = "#10B981" if score >= 70 else ("#EF4444" if score <= 30 else "#F59E0B")
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Truth Score", 'font': {'color': th["font"], 'size': 14}},
            number={'font': {'color': '#F8FAFC' if theme == "dark" else '#0F172A'}},
            gauge={
                'axis': {'range': [0, 100], 'tickcolor': th["grid"]},
                'bar': {'color': color},
                'steps': [{'range': [0, 100], 'color': th["track"]}],
                'threshold': {'line': {'color': color, 'width': 2}, 'thickness': 0.75, 'value': score}}))
        fig.update_layout(height=200, margin=dict(l=20, r=20, t=30, b=20),
                           paper_bgcolor=th["paper"], font={'color': th["font"], 'family': "Inter"})
        return fig

    @staticmethod
    def plot_bias_radar(bias_data, theme: str = "dark"):
        th = _DARK if (theme or "dark") == "dark" else _LIGHT
        categories = ['Political', 'Emotional', 'Corporate']
        values = [
            float(bias_data.get('political', 0)),
            float(bias_data.get('emotional', 0)),
            float(bias_data.get('corporate', 0)),
        ]
        # Close the polygon
        values_closed = values + values[:1]
        theta_closed = categories + categories[:1]
        fig = go.Figure(data=go.Scatterpolar(
            r=values_closed, theta=theta_closed, fill='toself',
            line_color='#6366F1', fillcolor='rgba(99, 102, 241, 0.22)',
            hovertemplate='%{theta}: %{r:.1f}<extra></extra>',
        ))
        fig.update_layout(
            polar=dict(
                bgcolor=th["track"] if theme == "dark" else "#F8FAFC",
                radialaxis=dict(visible=True, range=[0, 100], showticklabels=True, linecolor=th["grid"], gridcolor=th["grid"]),
                angularaxis=dict(linecolor=th["grid"], tickcolor=th["grid"], tickfont=dict(size=11)),
            ),
            showlegend=False, height=260,
            margin=dict(l=40, r=40, t=24, b=20),
            paper_bgcolor=th["paper"], font={'color': th["font"], 'family': "Inter"},
            annotations=[dict(text="0–100 bias intensity", x=0.5, y=-0.12, showarrow=False, font=dict(size=10, color=th["font"]))],
        )
        return fig

    @staticmethod
    def render_verdict_header(claim: str, verdict: str, score: float, pill_class: str) -> str:
        return f"""
        <div class="veritas-card" role="status" aria-live="polite">
          <div style="display:flex; justify-content:space-between; gap:12px; align-items:flex-start; flex-wrap:wrap;">
            <div style="flex:1; min-width:220px;">
              <div style="font-size:12px; font-weight:700; color:var(--accent-cyan); margin-bottom:4px;">INVESTIGATION DOSSIER</div>
              <div style="font-size:17px; font-weight:700; color:var(--text-primary); line-height:1.4;">{claim}</div>
            </div>
            <div style="text-align:right;">
              <span class="{pill_class}">{verdict} &bull; {score:.1f}%</span>
              <div style="font-size:11px; color:var(--text-secondary); margin-top:6px;">Bayesian consensus &bull; tier-weighted</div>
            </div>
          </div>
        </div>
        """

    @staticmethod
    def render_theater_stepper(steps: list) -> str:
        items = []
        for i, (label, state) in enumerate(steps, start=1):
            dot = "✓" if state == "done" else (str(i) if state == "todo" else "…")
            cls = "step-dot step-done" if state == "done" else ("step-dot pulse" if state == "active" else "step-dot")
            items.append(f'<div class="theater-step"><span class="{cls}">{dot}</span><span>{label}</span></div>')
        return f'<div class="veritas-card" aria-label="Agent progress">{"".join(items)}</div>'

    @staticmethod
    def render_empty_state(title: str, body: str, hint: str = "") -> str:
        return f"""
        <div class="veritas-card" style="text-align:center; padding:28px 20px;" role="status">
          <div style="font-size:28px; margin-bottom:8px;">🔍</div>
          <div style="font-weight:800; font-size:16px; color:var(--text-primary); margin-bottom:6px;">{title}</div>
          <div style="font-size:13px; color:var(--text-secondary); margin-bottom:6px;">{body}</div>
          <div style="font-size:12px; color:var(--text-secondary);">{hint}</div>
        </div>
        """

    @staticmethod
    def render_source_tier_badge(tier: str) -> str:
        """Render an HTML badge for a source tier (S, A, B, C, D, F)."""
        t = (tier or "C").upper()
        styles = {
            "S": "background: linear-gradient(135deg, #1e1b4b, #312e81); color: #c7d2fe; border: 1px solid #818cf8;",
            "A": "background: #064e3b; color: #a7f3d0; border: 1px solid #10b981;",
            "B": "background: #0c4a6e; color: #bae6fd; border: 1px solid #0284c7;",
            "C": "background: #78350f; color: #fde68a; border: 1px solid #d97706;",
            "D": "background: #3f3f46; color: #e4e4e7; border: 1px solid #71717a;",
            "F": "background: #4c0519; color: #fecdd3; border: 1px solid #f43f5e;"
        }
        labels = {
            "S": "Tier S (Peer-Reviewed / Primary)",
            "A": "Tier A (Institutional Registry)",
            "B": "Tier B (Major Wire / Investigative)",
            "C": "Tier C (Secondary Media)",
            "D": "Tier D (Regional / Opinion)",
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
        <div style="background:linear-gradient(135deg, #2e1065, #1e1b4b); border:1px solid #8b5cf6; border-radius:8px; padding:14px 18px; margin-bottom:16px;" role="alert">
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

    @staticmethod
    def render_circular_truth_gauge(score: float, confidence: float = 90.0, uncertainty: float = 10.0) -> str:
        """Render high-precision glowing circular SVG truth meter gauge."""
        color = "#10B981" if score >= 70 else ("#EF4444" if score <= 30 else "#F59E0B")
        circ = 339.29
        dash_offset = circ - (circ * (max(0.0, min(100.0, float(score))) / 100.0))
        verdict = "VERIFIED" if score >= 70 else ("REFUTED" if score <= 30 else "NUANCED")
        return f"""
        <div style="background:rgba(16,24,39,0.75); border:1px solid rgba(99,102,241,0.22); border-radius:14px; padding:20px; text-align:center;" role="img" aria-label="Truth score {score:.1f} percent, {verdict}">
          <h4 style="margin:0 0 10px 0; color:#94A3B8; font-size:13px; font-weight:600; text-transform:uppercase; letter-spacing:0.05em;">Ground Truth Index</h4>
          <svg width="150" height="150" viewBox="0 0 130 130" style="margin:0 auto; display:block;">
            <circle cx="65" cy="65" r="54" fill="none" stroke="#1E293B" stroke-width="10" />
            <circle cx="65" cy="65" r="54" fill="none" stroke="{color}" stroke-width="10"
                    stroke-dasharray="{circ}" stroke-dashoffset="{dash_offset}"
                    stroke-linecap="round" transform="rotate(-90 65 65)"
                    style="filter: drop-shadow(0 0 8px {color}); transition: stroke-dashoffset 1s ease;" />
            <text x="65" y="62" text-anchor="middle" font-family="'Outfit', sans-serif" font-size="26" font-weight="700" fill="#FFFFFF">{score:.1f}%</text>
            <text x="65" y="78" text-anchor="middle" font-family="'Inter', sans-serif" font-size="10" font-weight="600" fill="{color}">{verdict}</text>
          </svg>
          <div style="display:flex; justify-content:space-around; margin-top:14px; padding-top:10px; border-top:1px solid rgba(255,255,255,0.08); font-size:12px;">
            <div><span style="color:#94A3B8;">Confidence:</span> <b style="color:#F8FAFC;">{confidence:.1f}%</b></div>
            <div><span style="color:#94A3B8;">Uncertainty:</span> <b style="color:#38BDF8;">{uncertainty:.1f}%</b></div>
          </div>
        </div>
        """

    @staticmethod
    def render_deliberation_theater(council_reports: list) -> str:
        """Render the 5-Agent Deliberation Theater cards with live status checkmarks."""
        icons = {
            "CanonicalSourceHunter": "📜",
            "LinguisticAuditor": "🔍",
            "ContextAnchor": "⏳",
            "MythDebunker": "🚫",
            "ConsensusJudge": "⚖️"
        }
        cards = []
        for idx, rep in enumerate(council_reports, start=1):
            agent = rep.get("agent", "Agent")
            role = rep.get("role", "Auditor")
            stance = rep.get("stance", "SUPPORTED")
            conf = rep.get("confidence", 90.0)
            try:
                conf_f = float(conf)
            except Exception:
                conf_f = 90.0
            color = "#10B981" if stance == "SUPPORTED" else ("#EF4444" if stance == "REFUTED" else "#F59E0B")
            icon = icons.get(agent, "🤖")
            cards.append(f"""
            <div style="flex:1; min-width:180px; background:rgba(30,41,59,0.7); border:1px solid rgba(99,102,241,0.25); border-radius:10px; padding:12px; margin:4px; box-shadow:0 4px 12px rgba(0,0,0,0.2);">
              <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                <span style="font-size:18px;" aria-hidden="true">{icon}</span>
                <span style="background:rgba(16,185,129,0.15); color:{color}; border:1px solid {color}; border-radius:10px; padding:1px 6px; font-size:10px; font-weight:700;">{stance}</span>
              </div>
              <div style="font-size:11px; color:#94A3B8; font-weight:700;">STEP {idx}</div>
              <div style="font-weight:700; color:#F8FAFC; font-size:12px; margin-bottom:2px;">{agent}</div>
              <div style="font-size:10px; color:#94A3B8; margin-bottom:6px;">{role}</div>
              <div style="font-size:10px; color:#CBD5E1; font-weight:600;">Conf: {conf_f:.1f}%</div>
            </div>
            """)
        return f"""
        <div style="background:rgba(16,24,39,0.85); border:1px solid rgba(99,102,241,0.22); border-radius:12px; padding:14px; margin-bottom:14px;">
          <h4 style="margin:0 0 10px 0; color:#F8FAFC; font-size:14px; font-weight:700;">Multi-Agent Deliberation Theater</h4>
          <div style="display:flex; flex-wrap:wrap; gap:6px;">
            {''.join(cards)}
          </div>
        </div>
        """

    @staticmethod
    def render_consensus_matrix(matrix_rows: list) -> str:
        """Render 5-Agent Consensus Matrix table."""
        rows = []
        for r in matrix_rows:
            agent = r.get("agent", "Agent")
            role = r.get("role", "Role")
            stance = r.get("stance", "SUPPORTED")
            conf = r.get("confidence", "90%")
            color = "#10B981" if stance == "SUPPORTED" else ("#EF4444" if stance == "REFUTED" else "#F59E0B")
            rows.append(f"""
            <tr style="border-bottom:1px solid rgba(255,255,255,0.06); font-size:12px;">
              <td style="padding:8px 10px; color:#F8FAFC; font-weight:600;">{agent}</td>
              <td style="padding:8px 10px; color:#94A3B8;">{role}</td>
              <td style="padding:8px 10px; color:{color}; font-weight:700;">{stance}</td>
              <td style="padding:8px 10px; color:#CBD5E1;">{conf}</td>
            </tr>
            """)
        return f"""
        <div style="background:rgba(16,24,39,0.75); border:1px solid rgba(99,102,241,0.22); border-radius:12px; padding:14px; overflow-x:auto;">
          <h4 style="margin:0 0 10px 0; color:#F8FAFC; font-size:14px; font-weight:700;">5-Agent Consensus Matrix</h4>
          <table style="width:100%; border-collapse:collapse; text-align:left; min-width:520px;">
            <thead>
              <tr style="border-bottom:1px solid rgba(255,255,255,0.12); font-size:11px; color:#94A3B8; text-transform:uppercase;">
                <th style="padding:6px 10px;">Agent</th>
                <th style="padding:6px 10px;">Audit Dimension</th>
                <th style="padding:6px 10px;">Stance</th>
                <th style="padding:6px 10px;">Confidence</th>
              </tr>
            </thead>
            <tbody>
              {''.join(rows)}
            </tbody>
          </table>
        </div>
        """

    @staticmethod
    def render_source_drawer(source: dict) -> str:
        """Render slide-out source drawer card displaying Sanskrit shlokas and translations."""
        title = source.get("title") or source.get("work") or "Canonical Source"
        ref = source.get("reference", "Ref")
        orig = source.get("original_text", "")
        trans = source.get("translation", "")
        tier = source.get("tier", "S")
        url = source.get("url", "#")
        category = source.get("category", "Primary Source")
        edition = source.get("edition", "")
        badge = Visualizer.render_source_tier_badge(tier)
        return f"""
        <div style="background:rgba(30,41,59,0.92); border:1px solid rgba(16,185,129,0.3); border-radius:12px; padding:18px; margin-bottom:12px; box-shadow:0 8px 24px rgba(0,0,0,0.4);">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; gap:8px; flex-wrap:wrap;">
            <span style="font-weight:700; color:#F8FAFC; font-size:14px;">📜 {title}</span>
            {badge}
          </div>
          <div style="font-size:11px; color:#38BDF8; font-weight:600; margin-bottom:4px;">{ref} &bull; {category}</div>
          {f'<div style="font-size:11px; color:#94A3B8; margin-bottom:8px;">{edition}</div>' if edition else ''}
          <div class="scripture-verse" lang="sa">{orig}</div>
          <div style="font-size:13px; color:#E2E8F0; line-height:1.6; margin:10px 0;"><b>Authorized Edition:</b> {trans}</div>
          <div style="margin-top:10px; font-size:12px;">
            <a href="{url}" target="_blank" rel="noopener" style="color:#06B6D4; text-decoration:underline;">🔗 Open Primary Canonical Archive &rarr;</a>
          </div>
        </div>
        """
