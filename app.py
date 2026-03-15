import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from hallucination_engine import HallucinationEngine
import time

# --- Page Config ---
st.set_page_config(
    page_title="Hallucination Early Warning",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Premium Styling ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: #f8fafc;
    }
    
    .stTextArea textarea {
        background-color: rgba(255, 255, 255, 0.05) !important;
        color: #f8fafc !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
    }
    
    .card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 24px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 20px;
    }
    
    .high-risk {
        border-left: 5px solid #ef4444;
        background: rgba(239, 68, 68, 0.1);
    }
    
    .med-risk {
        border-left: 5px solid #f59e0b;
        background: rgba(245, 158, 11, 0.1);
    }
    
    .low-risk {
        border-left: 5px solid #10b981;
        background: rgba(16, 185, 129, 0.1);
    }
    
    h1, h2, h3 {
        color: #6366f1 !important;
        font-weight: 800 !important;
    }
    
    .stButton>button {
        background: linear-gradient(90deg, #6366f1 0%, #a855f7 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# --- Initialization ---
@st.cache_resource
def load_engine():
    return HallucinationEngine()

engine = load_engine()

# --- Sidebar ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3261/3261168.png", width=80)
    st.title("ShieldAI")
    st.markdown("### Hallucination Risk Radar")
    st.info("Detects inaccuracies before they reach your users.")
    
    st.divider()
    st.markdown("#### Config")
    threshold = st.slider("Strictness Threshold", 0, 100, 50)
    st.caption("Lower threshold = More sensitive detection")

# --- Header ---
st.title("🔴 Hallucination Risk Early Warning")
st.markdown("Analyze AI responses against factual references to pinpoint risks.")

# --- Layout ---
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("1. Input Data")
    reference = st.text_area("Reference Context (The Proof)", height=150, placeholder="Paste facts, documentation, or search results here...")
    ai_response = st.text_area("AI Generated Output", height=150, placeholder="Paste the response you want to verify...")
    
    analyze_btn = st.button("🚀 Analyze Hallucination Risk")
    st.markdown('</div>', unsafe_allow_html=True)

if analyze_btn and ai_response and reference:
    with st.spinner("Decomposing claims and verifying facts..."):
        claims = engine.extract_claims(ai_response)
        results = engine.analyze_claims(claims, reference)
        
        # Calculate overall risk
        avg_risk = sum(r['risk_score'] for r in results) / len(results) if results else 0
        
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("2. Risk Overview")
        
        # Gauge Chart
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = avg_risk,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Aggregate Risk Score", 'font': {'size': 24, 'color': "#f8fafc"}},
            gauge = {
                'axis': {'range': [None, 100], 'tickcolor': "#f8fafc"},
                'bar': {'color': "#6366f1"},
                'bgcolor': "rgba(0,0,0,0)",
                'steps': [
                    {'range': [0, 30], 'color': "rgba(16, 185, 129, 0.2)"},
                    {'range': [30, 70], 'color': "rgba(245, 158, 11, 0.2)"},
                    {'range': [70, 100], 'color': "rgba(239, 68, 68, 0.2)"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': threshold
                }
            }
        ))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font={'color': "#f8fafc", 'family': "Inter"}, height=250, margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Results Section ---
    st.divider()
    
    res_col1, res_col2 = st.columns([2, 1])
    
    with res_col1:
        st.subheader("🔍 Claim Breakdown")
        for res in results:
            risk_class = "low-risk"
            if res['risk_score'] > 70: risk_class = "high-risk"
            elif res['risk_score'] > 30: risk_class = "med-risk"
            
            st.markdown(f"""
            <div class="card {risk_class}">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <p style="margin:0; font-weight:600;">{res['claim']}</p>
                    <span style="background:rgba(255,255,255,0.1); padding:4px 12px; border-radius:20px; font-size:12px;">
                        Risk: {res['risk_score']}%
                    </span>
                </div>
                <p style="font-size:14px; opacity:0.8; margin-top:8px;">
                    <b>Verdict:</b> {res['label'].capitalize()} (Confidence: {res['confidence']:.2f})
                </p>
            </div>
            """, unsafe_allow_html=True)

    with res_col2:
        st.subheader("🛡️ Safe Rewrite")
        rewrite = engine.suggest_rewrite(results)
        st.markdown('<div class="card" style="background: rgba(99, 102, 241, 0.1); border-color: rgba(99, 102, 241, 0.3);">', unsafe_allow_html=True)
        st.markdown(f"*{rewrite}*")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.download_button("Download Report", "...")

elif analyze_btn:
    st.warning("Please provide both reference context and AI response.")
else:
    # Landing State
    st.info("Waiting for input to start verification radar...")
    
    # Showcase example
    with st.expander("See an example"):
        st.markdown("""
        **Reference:** "The Eiffel Tower is located in Paris, France. It was completed in 1889 for the World's Fair."
        **AI Response:** "The Eiffel Tower is in Berlin and was built in 1920."
        *Result:* High Risk detection for Berlin and 1920.
        """)
