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
