import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from components.agent import analyze_with_agent, ask_followup
from components.blockchain import parse_blockchain_csv, get_blockchain_summary

st.set_page_config(
    page_title="CyberSentinel AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600;700&display=swap');
:root {
    --bg-primary: #020408;
    --bg-secondary: #050d14;
    --bg-card: #080f18;
    --neon-cyan: #00f5ff;
    --neon-red: #ff2d55;
    --neon-orange: #ff6b35;
    --neon-yellow: #ffd60a;
    --neon-green: #39ff14;
    --neon-purple: #bf5af2;
    --text-primary: #e8f4f8;
    --text-dim: #4a7a8a;
    --grid-color: rgba(0, 245, 255, 0.03);
}
* { box-sizing: border-box; }
.stApp { background: var(--bg-primary) !important; font-family: 'Rajdhani', sans-serif !important; }
.stApp::before {
    content: '';
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background-image: linear-gradient(var(--grid-color) 1px, transparent 1px), linear-gradient(90deg, var(--grid-color) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
    z-index: 0;
}
.main .block-container { padding: 1.5rem 2rem !important; max-width: 1400px !important; }
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
.hero-logo {
    font-family: 'Orbitron', monospace;
    font-size: 3.8rem; font-weight: 900; letter-spacing: 0.08em;
    background: linear-gradient(135deg, #00f5ff 0%, #ffffff 40%, #00f5ff 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    text-align: center; line-height: 1; margin-bottom: 0.3rem;
}
.hero-tagline {
    font-family: 'Share Tech Mono', monospace; font-size: 0.75rem;
    color: var(--neon-cyan); letter-spacing: 0.3em;
    text-transform: uppercase; opacity: 0.7; text-align: center;
}
.hero-divider {
    width: 100%; height: 1px;
    background: linear-gradient(90deg, transparent, var(--neon-cyan), transparent);
    margin: 1.5rem 0; opacity: 0.4;
}
.status-bar {
    display: flex; align-items: center; gap: 1.5rem;
    padding: 0.6rem 1.2rem;
    background: rgba(0, 245, 255, 0.03);
    border: 1px solid rgba(0, 245, 255, 0.1);
    margin-bottom: 1.5rem;
    font-family: 'Share Tech Mono', monospace; font-size: 0.7rem; color: var(--text-dim);
}
.status-dot {
    width: 6px; height: 6px; border-radius: 50%;
    background: var(--neon-green); box-shadow: 0 0 8px var(--neon-green);
    animation: pulse 2s infinite; flex-shrink: 0;
}
@keyframes pulse {
    0%, 100% { opacity: 1; box-shadow: 0 0 8px var(--neon-green); }
    50% { opacity: 0.4; box-shadow: 0 0 3px var(--neon-green); }
}
.status-item { color: var(--neon-cyan); }
.metric-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-bottom: 1.5rem; }
.metric-card {
    background: var(--bg-card); border: 1px solid rgba(0, 245, 255, 0.1);
    border-top: 2px solid var(--neon-cyan); padding: 1rem 1.2rem;
}
.metric-label { font-family: 'Share Tech Mono', monospace; font-size: 0.62rem; color: var(--text-dim); letter-spacing: 0.2em; text-transform: uppercase; margin-bottom: 0.4rem; }
.metric-value { font-family: 'Orbitron', monospace; font-size: 1.1rem; font-weight: 700; color: var(--neon-cyan); }
.section-header {
    font-family: 'Orbitron', monospace; font-size: 0.75rem; font-weight: 700;
    letter-spacing: 0.25em; text-transform: uppercase; color: var(--neon-cyan);
    margin-bottom: 1rem; display: flex; align-items: center; gap: 0.8rem;
}
.section-header::after { content: ''; flex: 1; height: 1px; background: linear-gradient(90deg, rgba(0,245,255,0.3), transparent); }
.threat-banner { padding: 1.5rem 2rem; margin: 1.5rem 0; display: flex; align-items: center; gap: 2rem; }
.threat-banner-critical { background: linear-gradient(135deg, rgba(255,45,85,0.12), rgba(255,45,85,0.04)); border: 1px solid rgba(255,45,85,0.4); border-left: 4px solid var(--neon-red); }
.threat-banner-high { background: linear-gradient(135deg, rgba(255,107,53,0.12), rgba(255,107,53,0.04)); border: 1px solid rgba(255,107,53,0.4); border-left: 4px solid var(--neon-orange); }
.threat-banner-medium { background: linear-gradient(135deg, rgba(255,214,10,0.12), rgba(255,214,10,0.04)); border: 1px solid rgba(255,214,10,0.4); border-left: 4px solid var(--neon-yellow); }
.threat-banner-low, .threat-banner-safe { background: linear-gradient(135deg, rgba(57,255,20,0.08), rgba(57,255,20,0.02)); border: 1px solid rgba(57,255,20,0.3); border-left: 4px solid var(--neon-green); }
.threat-level-text { font-family: 'Orbitron', monospace; font-size: 2.2rem; font-weight: 900; letter-spacing: 0.1em; line-height: 1; }
.threat-score-text { font-family: 'Share Tech Mono', monospace; font-size: 0.75rem; color: var(--text-dim); letter-spacing: 0.15em; margin-top: 0.3rem; }
.threat-summary-text { font-family: 'Rajdhani', sans-serif; font-size: 1rem; color: var(--text-primary); line-height: 1.5; opacity: 0.85; }
.threat-card { background: var(--bg-card); border: 1px solid rgba(255,255,255,0.06); padding: 1.2rem 1.4rem; margin: 0.6rem 0; transition: transform 0.15s ease; }
.threat-card:hover { transform: translateX(3px); }
.threat-card-critical { border-left: 3px solid var(--neon-red); }
.threat-card-high { border-left: 3px solid var(--neon-orange); }
.threat-card-medium { border-left: 3px solid var(--neon-yellow); }
.threat-card-low { border-left: 3px solid var(--neon-green); }
.threat-card-title { font-family: 'Orbitron', monospace; font-size: 0.75rem; font-weight: 700; letter-spacing: 0.1em; margin-bottom: 0.5rem; }
.threat-card-body { font-family: 'Rajdhani', sans-serif; font-size: 0.95rem; color: rgba(232,244,248,0.7); margin-bottom: 0.8rem; line-height: 1.4; }
.threat-card-meta { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; }
.threat-meta-item { background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06); padding: 0.5rem 0.7rem; }
.threat-meta-label { font-family: 'Share Tech Mono', monospace; font-size: 0.58rem; color: var(--text-dim); letter-spacing: 0.2em; text-transform: uppercase; margin-bottom: 0.2rem; }
.threat-meta-value { font-family: 'Rajdhani', sans-serif; font-size: 0.85rem; color: var(--text-primary); line-height: 1.3; }
.info-panel { background: var(--bg-card); border: 1px solid rgba(0, 245, 255, 0.08); padding: 1.2rem 1.4rem; height: 100%; }
.info-panel-title { font-family: 'Orbitron', monospace; font-size: 0.65rem; font-weight: 700; letter-spacing: 0.2em; text-transform: uppercase; color: var(--text-dim); margin-bottom: 0.8rem; padding-bottom: 0.6rem; border-bottom: 1px solid rgba(0,245,255,0.08); }
.info-panel-body { font-family: 'Rajdhani', sans-serif; font-size: 0.95rem; color: rgba(232,244,248,0.75); line-height: 1.5; }
.action-item { display: flex; gap: 0.8rem; align-items: flex-start; padding: 0.7rem 0.9rem; margin: 0.4rem 0; background: rgba(0,245,255,0.03); border: 1px solid rgba(0,245,255,0.08); font-family: 'Share Tech Mono', monospace; font-size: 0.75rem; color: var(--text-primary); line-height: 1.4; }
.action-number { color: var(--neon-cyan); flex-shrink: 0; opacity: 0.6; }
.good-news { background: rgba(57,255,20,0.04); border: 1px solid rgba(57,255,20,0.2); border-left: 3px solid var(--neon-green); padding: 1rem 1.2rem; font-family: 'Rajdhani', sans-serif; font-size: 0.95rem; color: rgba(57,255,20,0.9); line-height: 1.4; }
.qa-panel { background: var(--bg-card); border: 1px solid rgba(191,90,242,0.2); border-top: 2px solid var(--neon-purple); padding: 1.4rem; margin-top: 1rem; }
.agent-answer { background: rgba(191,90,242,0.05); border: 1px solid rgba(191,90,242,0.15); border-left: 3px solid var(--neon-purple); padding: 1rem 1.2rem; font-family: 'Rajdhani', sans-serif; font-size: 1rem; color: var(--text-primary); line-height: 1.5; margin-top: 0.8rem; }
.stTextInput > div > div > input, .stTextArea > div > div > textarea { background: var(--bg-card) !important; border: 1px solid rgba(0,245,255,0.15) !important; border-radius: 0 !important; color: var(--text-primary) !important; font-family: 'Share Tech Mono', monospace !important; font-size: 0.8rem !important; }
.stButton > button { background: transparent !important; border: 1px solid var(--neon-cyan) !important; color: var(--neon-cyan) !important; font-family: 'Orbitron', monospace !important; font-size: 0.8rem !important; font-weight: 700 !important; letter-spacing: 0.2em !important; width: 100% !important; transition: all 0.2s ease !important; text-transform: uppercase !important; border-radius: 0 !important; }
.stButton > button:hover { background: rgba(0, 245, 255, 0.08) !important; box-shadow: 0 0 20px rgba(0, 245, 255, 0.2) !important; }
.stButton > button:disabled { border-color: rgba(0, 245, 255, 0.2) !important; color: rgba(0, 245, 255, 0.2) !important; }
[data-testid="stSidebar"] { background: var(--bg-secondary) !important; border-right: 1px solid rgba(0,245,255,0.08) !important; }
.stDownloadButton > button { background: transparent !important; border: 1px solid rgba(0,245,255,0.2) !important; color: var(--neon-cyan) !important; font-family: 'Share Tech Mono', monospace !important; font-size: 0.7rem !important; letter-spacing: 0.1em !important; border-radius: 0 !important; }
.stFileUploader { border-radius: 0 !important; }
</style>
""", unsafe_allow_html=True)
# ── HERO HEADER ──────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding:2.5rem 0 1.5rem;text-align:center;position:relative;">
    <div class="hero-logo">⬡ CYBERSENTINEL</div>
    <div class="hero-tagline">Autonomous Threat Detection · Agentic AI · Sentinel Hack 6.0</div>
</div>
<div class="hero-divider"></div>
""", unsafe_allow_html=True)

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""<div style="font-family:'Orbitron',monospace;font-size:0.7rem;
    letter-spacing:0.2em;color:#4a7a8a;text-transform:uppercase;margin-bottom:1rem;
    padding-bottom:0.5rem;border-bottom:1px solid rgba(0,245,255,0.1);">
    Control Panel</div>""", unsafe_allow_html=True)

    api_key = st.text_input("GROQ API KEY", type="password", placeholder="gsk_...")

    st.markdown("<div style='height:1px;background:rgba(0,245,255,0.08);margin:1rem 0'></div>", unsafe_allow_html=True)

    mode = st.radio("ANALYSIS MODE", [
        "🖥️  System Log File",
        "⛓️  Blockchain Transactions",
        "✏️  Paste Raw Text"
    ])

    st.markdown("<div style='height:1px;background:rgba(0,245,255,0.08);margin:1rem 0'></div>", unsafe_allow_html=True)

    st.markdown("""<div style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;
    letter-spacing:0.2em;color:#4a7a8a;text-transform:uppercase;margin-bottom:0.5rem">
    Sample Data</div>""", unsafe_allow_html=True)

    try:
        with open("logs/sample_system.log", "r") as f:
            st.download_button("⬇ system.log", f.read(), "sample_system.log", "text/plain", use_container_width=True)
        with open("data/sample_transactions.csv", "r") as f:
            st.download_button("⬇ transactions.csv", f.read(), "sample_transactions.csv", "text/csv", use_container_width=True)
    except:
        pass

    st.markdown("<div style='height:1px;background:rgba(0,245,255,0.08);margin:1rem 0'></div>", unsafe_allow_html=True)
    st.markdown("""<div style="font-family:'Share Tech Mono',monospace;font-size:0.62rem;
    color:#4a7a8a;line-height:2">
    DOMAIN // AGENTIC AI<br>
    DOMAIN // CYBER SECURITY<br>
    EVENT &nbsp;// SENTINEL HACK 6.0<br>
    MODE &nbsp;&nbsp;// SOLO WARRIOR 🔥
    </div>""", unsafe_allow_html=True)

if api_key:
    os.environ["GROQ_API_KEY"] = api_key

# ── STATUS BAR ────────────────────────────────────────────────────────────────
total_analyses = st.session_state.get("total_analyses", 0)
st.markdown(f"""
<div class="status-bar">
    <div class="status-dot"></div>
    <span>SYSTEM ONLINE</span>
    <span style="color:rgba(74,122,138,0.4)">|</span>
    <span>MODEL: <span class="status-item">LLAMA-3.3-70B</span></span>
    <span style="color:rgba(74,122,138,0.4)">|</span>
    <span>ENGINE: <span class="status-item">GROQ</span></span>
    <span style="color:rgba(74,122,138,0.4)">|</span>
    <span>MODE: <span class="status-item">AGENTIC</span></span>
    <span style="color:rgba(74,122,138,0.4)">|</span>
    <span>ANALYSES: <span class="status-item">{total_analyses}</span></span>
</div>
""", unsafe_allow_html=True)

# ── METRIC CARDS ──────────────────────────────────────────────────────────────
st.markdown("""
<div class="metric-grid">
    <div class="metric-card">
        <div class="metric-label">AI Engine</div>
        <div class="metric-value">LLaMA 3.3</div>
    </div>
    <div class="metric-card">
        <div class="metric-label">Agent Mode</div>
        <div class="metric-value">ACTIVE</div>
    </div>
    <div class="metric-card">
        <div class="metric-label">Domains</div>
        <div class="metric-value">AI + CYBER</div>
    </div>
    <div class="metric-card">
        <div class="metric-label">Threat DB</div>
        <div class="metric-value">LIVE</div>
    </div>
</div>
""", unsafe_allow_html=True)
# ── INPUT SECTION ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">◈ Data Input</div>', unsafe_allow_html=True)

data_text = None
data_type = None

if mode == "🖥️  System Log File":
    uploaded = st.file_uploader("UPLOAD SYSTEM LOG (.log / .txt)", type=["log", "txt"])
    if uploaded:
        data_text = uploaded.read().decode("utf-8")
        data_type = "system log"
        st.markdown(f"""<div style="font-family:'Share Tech Mono',monospace;font-size:0.7rem;
        color:#39ff14;padding:0.5rem;background:rgba(57,255,20,0.04);
        border:1px solid rgba(57,255,20,0.2)">
        ✓ LOADED: {uploaded.name} · {len(data_text.splitlines())} LINES
        </div>""", unsafe_allow_html=True)
        with st.expander("▸ PREVIEW RAW DATA"):
            st.code(data_text[:1500] + ("\n[truncated...]" if len(data_text) > 1500 else ""), language="bash")

elif mode == "⛓️  Blockchain Transactions":
    uploaded = st.file_uploader("UPLOAD TRANSACTION DATA (.csv)", type=["csv"])
    if uploaded:
        raw_csv = uploaded.read().decode("utf-8")
        df = parse_blockchain_csv(raw_csv)
        summary = get_blockchain_summary(df)
        data_text = summary
        data_type = "blockchain transaction"
        st.markdown(f"""<div style="font-family:'Share Tech Mono',monospace;font-size:0.7rem;
        color:#39ff14;padding:0.5rem;background:rgba(57,255,20,0.04);
        border:1px solid rgba(57,255,20,0.2)">
        ✓ LOADED: {len(df)} TRANSACTIONS PARSED
        </div>""", unsafe_allow_html=True)
        with st.expander("▸ TRANSACTION TABLE"):
            st.dataframe(df, use_container_width=True, hide_index=True)
        col_a, col_b = st.columns(2)
        with col_a:
            fig = px.bar(df, x="from_address", y="value_eth",
                         title="ETH Volume by Sender",
                         color="value_eth",
                         color_continuous_scale=[[0,"#0a1628"],[1,"#ff2d55"]])
            fig.update_layout(height=280,
                              plot_bgcolor='rgba(0,0,0,0)',
                              paper_bgcolor='rgba(0,0,0,0)',
                              font=dict(family="Share Tech Mono", color="#4a7a8a", size=10),
                              title_font=dict(family="Orbitron", color="#00f5ff", size=11),
                              xaxis=dict(gridcolor='rgba(0,245,255,0.05)', tickangle=45),
                              yaxis=dict(gridcolor='rgba(0,245,255,0.05)'))
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            status_counts = df['status'].value_counts().reset_index()
            fig2 = px.pie(status_counts, names='status', values='count',
                          title="Transaction Status",
                          color_discrete_sequence=['#00f5ff','#ff2d55','#ffd60a'])
            fig2.update_layout(height=280,
                               plot_bgcolor='rgba(0,0,0,0)',
                               paper_bgcolor='rgba(0,0,0,0)',
                               font=dict(family="Share Tech Mono", color="#4a7a8a", size=10),
                               title_font=dict(family="Orbitron", color="#00f5ff", size=11))
            st.plotly_chart(fig2, use_container_width=True)

elif mode == "✏️  Paste Raw Text":
    data_text = st.text_area("PASTE SECURITY DATA", height=180,
        placeholder="Paste logs, error messages, network traffic, anything suspicious...")
    data_type = "security"

# ── ANALYZE BUTTON ────────────────────────────────────────────────────────────
st.markdown("<div style='margin:1.5rem 0 0.5rem'>", unsafe_allow_html=True)
analyze_clicked = st.button(
    "◈  INITIATE THREAT ANALYSIS",
    type="primary",
    use_container_width=True,
    disabled=not (data_text and api_key)
)
st.markdown("</div>", unsafe_allow_html=True)

if not api_key:
    st.markdown("""<div style="font-family:'Share Tech Mono',monospace;font-size:0.7rem;
    color:#ffd60a;padding:0.5rem;background:rgba(255,214,10,0.04);
    border:1px solid rgba(255,214,10,0.15)">
    ⚠ INSERT GROQ API KEY IN SIDEBAR TO ACTIVATE
    </div>""", unsafe_allow_html=True)

# ── RUN ANALYSIS ──────────────────────────────────────────────────────────────
if analyze_clicked and data_text and api_key:
    with st.spinner("AGENT SCANNING · AUTONOMOUS THREAT DETECTION IN PROGRESS"):
        try:
            result = analyze_with_agent(data_text, data_type)
            st.session_state["last_result"] = result
            st.session_state["last_data"] = data_text
            st.session_state["total_analyses"] = total_analyses + 1
            st.rerun()
        except Exception as e:
            st.markdown(f"""<div style="font-family:'Share Tech Mono',monospace;font-size:0.75rem;
            color:#ff2d55;padding:0.8rem;background:rgba(255,45,85,0.05);
            border:1px solid rgba(255,45,85,0.2)">✗ ANALYSIS FAILED: {str(e)}</div>""",
            unsafe_allow_html=True)

# ── DISPLAY RESULTS ───────────────────────────────────────────────────────────
if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    data_text_saved = st.session_state.get("last_data", "")

    st.markdown("<div style='margin-top:2rem'>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">◈ Threat Analysis Report</div>', unsafe_allow_html=True)

    level = result.get("threat_level", "UNKNOWN")
    score = result.get("threat_score", 0)
    summary = result.get("summary", "")

    level_colors = {
        "CRITICAL": "#ff2d55", "HIGH": "#ff6b35",
        "MEDIUM": "#ffd60a", "LOW": "#39ff14", "SAFE": "#39ff14"
    }
    color = level_colors.get(level, "#00f5ff")
    css_level = level.lower() if level in ["CRITICAL","HIGH","MEDIUM","LOW","SAFE"] else "low"

    st.markdown(f"""
    <div class="threat-banner threat-banner-{css_level}">
        <div>
            <div class="threat-level-text" style="color:{color}">{level}</div>
            <div class="threat-score-text">THREAT SCORE: {score}/100</div>
        </div>
        <div style="width:1px;height:50px;background:rgba(255,255,255,0.1)"></div>
        <div class="threat-summary-text">{summary}</div>
    </div>
    """, unsafe_allow_html=True)

    col_gauge, col_space = st.columns([1, 2])
    with col_gauge:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            number={'font': {'family': 'Orbitron', 'color': color, 'size': 32}},
            gauge={
                'axis': {'range': [0, 100],
                         'tickfont': {'family': 'Share Tech Mono', 'color': '#4a7a8a', 'size': 10},
                         'tickcolor': '#4a7a8a'},
                'bar': {'color': color, 'thickness': 0.25},
                'bgcolor': 'rgba(0,0,0,0)',
                'bordercolor': 'rgba(0,245,255,0.1)',
                'steps': [
                    {'range': [0, 30], 'color': 'rgba(57,255,20,0.08)'},
                    {'range': [30, 70], 'color': 'rgba(255,214,10,0.08)'},
                    {'range': [70, 100], 'color': 'rgba(255,45,85,0.08)'}
                ],
            }
        ))
        fig_gauge.update_layout(
            height=220, margin=dict(l=20,r=20,t=20,b=10),
            paper_bgcolor='rgba(0,0,0,0)',
            font={'color': '#4a7a8a'}
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    threats = result.get("threats_found", [])
    if threats:
        st.markdown(f'<div class="section-header">◈ {len(threats)} Threat(s) Identified</div>', unsafe_allow_html=True)
        for threat in threats:
            sev = threat.get("severity", "LOW").lower()
            sev_color = {"critical":"#ff2d55","high":"#ff6b35","medium":"#ffd60a","low":"#39ff14"}.get(sev,"#00f5ff")
            st.markdown(f"""
<div class="threat-card threat-card-{sev}">
    <div class="threat-card-title" style="color:{sev_color}">
        [{threat.get('severity')}] {threat.get('name','').upper()}
    </div>
    <div class="threat-card-body">{threat.get('description','')}</div>
    <div class="threat-card-meta">
        <div class="threat-meta-item">
            <div class="threat-meta-label">Evidence</div>
            <div class="threat-meta-value">{threat.get('line_reference','')}</div>
        </div>
        <div class="threat-meta-item">
            <div class="threat-meta-label">Recommended Action</div>
            <div class="threat-meta-value">{threat.get('what_to_do','')}</div>
        </div>
    </div>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown(f"""
<div class="info-panel">
    <div class="info-panel-title">◈ Attacker Profile</div>
    <div class="info-panel-body">{result.get('attacker_profile','')}</div>
</div>""", unsafe_allow_html=True)
        st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
        st.markdown(f'<div class="good-news">✓ {result.get("good_news","")}</div>', unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="info-panel"><div class="info-panel-title">◈ Immediate Actions Required</div>', unsafe_allow_html=True)
        for i, action in enumerate(result.get("immediate_actions", []), 1):
            st.markdown(f"""<div class="action-item">
<span class="action-number">[{i:02d}]</span>
<span>{action}</span>
</div>""", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">◈ Agent Intelligence Interface</div>', unsafe_allow_html=True)
    st.markdown('<div class="qa-panel">', unsafe_allow_html=True)
    st.markdown("""<div style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;
    color:#bf5af2;letter-spacing:0.15em;margin-bottom:0.8rem">
    AGENTIC FOLLOW-UP — ASK ANYTHING ABOUT THIS ANALYSIS</div>""", unsafe_allow_html=True)

    followup_q = st.text_input("QUERY", placeholder="Is my server fully compromised? What is the attacker's next move?")
    if st.button("◈  QUERY AGENT", disabled=not followup_q):
        with st.spinner("AGENT PROCESSING QUERY"):
            try:
                answer = ask_followup(data_text_saved, result, followup_q)
                st.markdown(f'<div class="agent-answer">{answer}</div>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Query failed: {str(e)}")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    import json
    st.download_button(
        "⬇  EXPORT FULL THREAT REPORT (.JSON)",
        json.dumps(result, indent=2),
        "cybersentinel_report.json",
        "application/json",
        use_container_width=True
    )