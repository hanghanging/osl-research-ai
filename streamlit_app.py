import streamlit as st
import time
from agent.analyst import OSLAnalyst, get_market_signal_summary

st.set_page_config(page_title="OSL Research AI", page_icon="📊", layout="centered")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

try:
    valid_codes = st.secrets["access_codes"]
except:
    valid_codes = ["OSL2026", "RESEARCH01", "ADAM2026"]

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
    
    * {
        font-family: 'Inter', sans-serif !important;
    }
    
    body {
        background: #0A0A0A;
    }
    
    .stApp {
        background: #0A0A0A;
    }
    
    .osl-header {
        background: #0A0A0A;
        border-bottom: 1px solid #AAFF00;
        padding: 16px 0 24px 0;
        margin-bottom: 24px;
    }
    
    .osl-logo {
        font-size: 13px;
        font-weight: 700;
        color: #AAFF00;
        letter-spacing: 2px;
        text-transform: uppercase;
    }
    
    .osl-title {
        font-size: 32px;
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.1;
        margin: 8px 0 4px 0;
    }
    
    .osl-subtitle {
        font-size: 14px;
        color: #888888;
        letter-spacing: 0.5px;
    }
    
    .metric-card {
        background: #1A1A1A;
        border: 1px solid #2A2A2A;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
    }
    
    .metric-label {
        font-size: 11px;
        color: #666666;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 6px;
    }
    
    .metric-value {
        font-size: 20px;
        font-weight: 700;
        color: #FFFFFF;
    }
    
    .metric-value.positive {
        color: #AAFF00;
    }
    
    .metric-value.negative {
        color: #FF4444;
    }
    
    .quick-btn {
        background: #1A1A1A;
        border: 1px solid #2A2A2A;
        color: #FFFFFF;
        padding: 10px 16px;
        border-radius: 6px;
        font-size: 13px;
        cursor: pointer;
        transition: all 0.2s;
        width: 100%;
        text-align: left;
    }
    
    .quick-btn:hover {
        border-color: #AAFF00;
        background: #1F2A0A;
    }
    
    .user-message {
        background: #1A1A1A;
        border: 1px solid #2A2A2A;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
    }
    
    .assistant-message {
        background: #0F1F00;
        border: 1px solid #AAFF00;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
    }
    
    .auth-container {
        max-width: 400px;
        margin: 80px auto;
        text-align: center;
    }
    
    .auth-badge {
        background: #0F2A00;
        border: 1px solid #AAFF00;
        color: #AAFF00;
        padding: 4px 12px;
        border-radius: 4px;
        font-size: 11px;
        letter-spacing: 1px;
        display: inline-block;
        text-transform: uppercase;
    }
    
    .osl-footer {
        border-top: 1px solid #1A1A1A;
        padding-top: 16px;
        margin-top: 32px;
        text-align: center;
        font-size: 11px;
        color: #444444;
    }
    
    .auth-title {
        font-size: 32px;
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.1;
        margin: 8px 0 4px 0;
    }
    
    .auth-subtitle {
        font-size: 14px;
        color: #888888;
        letter-spacing: 0.5px;
    }
    
    .auth-footer {
        text-align: center;
        color: #444444;
        font-size: 12px;
        margin-top: 32px;
    }
    
    .stButton > button {
        background: #1A1A1A;
        border: 1px solid #2A2A2A;
        color: #FFFFFF;
        border-radius: 6px;
        padding: 10px 16px;
        transition: all 0.2s;
    }
    
    .stButton > button:hover {
        border-color: #AAFF00;
        background: #1F2A0A;
    }
    
    .stTextInput > div > div > input {
        background: #1A1A1A;
        border: 1px solid #2A2A2A;
        color: #FFFFFF;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #AAFF00;
    }
    
    div[data-testid="stChatMessage"] {
        background: transparent;
    }
    
    div[data-testid="stChatMessageContent"] {
        background: #1A1A1A;
        border: 1px solid #2A2A2A;
        border-radius: 8px;
    }
    
    div[data-testid="stChatMessage"][data-testid="user"] div[data-testid="stChatMessageContent"] {
        background: #1A1A1A;
        border: 1px solid #2A2A2A;
    }
    
    div[data-testid="stChatMessage"][data-testid="assistant"] div[data-testid="stChatMessageContent"] {
        background: #0F1F00;
        border: 1px solid #AAFF00;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.authenticated:
    st.markdown(
        """
        <div class="auth-container">
            <div class="auth-badge">OSL RESEARCH</div>
            <h1 class="auth-title">Market Intelligence<br>for AI Systems</h1>
            <p class="auth-subtitle">Restricted access. Authorized users only.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("auth_form"):
        code_input = st.text_input(
            "ACCESS CODE", type="password", placeholder="Enter your access code"
        )
        submit_btn = st.form_submit_button("SUBMIT ACCESS CODE")

    if submit_btn:
        if code_input in valid_codes:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Invalid access code. Contact your OSL Research representative.")

    st.markdown(
        '<div class="auth-footer">Contact your OSL Research representative for access.</div>',
        unsafe_allow_html=True,
    )
    st.stop()

st.markdown(
    """
    <div class="osl-header">
        <div class="osl-logo">OSL RESEARCH</div>
        <div class="osl-title">OSL Research AI</div>
        <div class="osl-subtitle">Market Intelligence · Research Signals · Risk Hooks</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<span class="auth-badge">✓ AUTHORIZED</span>', unsafe_allow_html=True)
st.markdown("---")
st.markdown(
    """
    <style>
    hr {
        border-top: 1px solid #AAFF00;
        margin: 8px 0 24px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "analyst" not in st.session_state:
    st.session_state.analyst = OSLAnalyst()

with st.spinner("Loading market data..."):
    signal = get_market_signal_summary()

data = signal.get("data", {})
fg = data.get("fear_greed", {})
derivs = data.get("derivatives", {})
onchain = data.get("onchain", {})

fg_value = fg.get("value", "--")
fg_class = fg.get("value_classification", "Neutral")
funding_rate = derivs.get("funding_rate", 0) * 100
mvrv = onchain.get("mvrv", "--")

fg_color_class = (
    "positive"
    if fg_value != "--" and int(fg_value) >= 50
    else "negative"
    if fg_value != "--" and int(fg_value) <= 30
    else ""
)
funding_color_class = "positive" if funding_rate <= 0 else "negative"
mvrv_color_class = (
    "positive"
    if mvrv != "--" and float(mvrv) < 1
    else "negative"
    if mvrv != "--" and float(mvrv) > 3.5
    else ""
)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">BTC Price</div>
            <div class="metric-value">$67,420</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">Fear & Greed</div>
            <div class="metric-value {fg_color_class}">{fg_value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">Funding Rate</div>
            <div class="metric-value {funding_color_class}">{funding_rate:.3f}%</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col4:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">MVRV</div>
            <div class="metric-value {mvrv_color_class}">{mvrv}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("")

col_btn1, col_btn2, col_btn3 = st.columns(3)
with col_btn1:
    if st.button("📈 BTC 现在该看多还是看空？", key="btn1"):
        st.session_state.quick_question = "BTC 现在该看多还是看空？"
with col_btn2:
    if st.button("🔍 当前市场结构如何？", key="btn2"):
        st.session_state.quick_question = "当前市场结构如何？"
with col_btn3:
    if st.button("⚠️ 有哪些风险信号？", key="btn3"):
        st.session_state.quick_question = "有哪些风险信号？"

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if "quick_question" in st.session_state:
    question = st.session_state.quick_question
    del st.session_state.quick_question
    st.chat_input("Ask about BTC market...", key="dynamic_input")

default_question = ""
if "quick_question" in st.session_state:
    default_question = st.session_state.quick_question
    del st.session_state.quick_question

prompt = st.chat_input("Ask about BTC market...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("正在分析市场数据..."):
            response = st.session_state.analyst.ask(prompt)
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()

st.markdown("")
st.markdown(
    '<div class="osl-footer">OSL Research AI | Demo v1 — Not for distribution</div>',
    unsafe_allow_html=True,
)
