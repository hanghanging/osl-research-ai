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

if not st.session_state.authenticated:
    st.markdown(
        """
        <style>
        .auth-title {
            font-size: 32px;
            font-weight: 700;
            text-align: center;
            margin-bottom: 8px;
        }
        .auth-subtitle {
            font-size: 16px;
            color: #8899A6;
            text-align: center;
            margin-bottom: 32px;
        }
        .auth-divider {
            text-align: center;
            color: #2D3748;
            margin: 24px 0;
        }
        .auth-footer {
            text-align: center;
            color: #66777F;
            font-size: 12px;
            margin-top: 32px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="auth-title">📊 OSL Research AI</div>', unsafe_allow_html=True
    )
    st.markdown(
        '<div class="auth-subtitle">市场智能 · 研究信号 · AI 驱动分析</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="auth-divider">──────────────────────</div>')

    st.markdown("**Access Code**")

    with st.form("auth_form"):
        code_input = st.text_input(
            "Enter access code", type="password", label_visibility="collapsed"
        )
        submit_btn = st.form_submit_button("Submit")

    st.markdown(
        '<div class="auth-divider">──────────────────────</div>', unsafe_allow_html=True
    )

    if submit_btn:
        if code_input in valid_codes:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Invalid access code. Contact your OSL Research representative.")

    st.markdown(
        '<div class="auth-footer">This platform is restricted to invited users only.<br>Contact your OSL Research representative for access.</div>',
        unsafe_allow_html=True,
    )
    st.stop()

st.markdown(
    """
    <style>
    .header-title {
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .header-subtitle {
        font-size: 14px;
        color: #8899A6;
        margin-bottom: 8px;
    }
    .header-demo {
        font-size: 12px;
        color: #66777F;
        margin-bottom: 20px;
    }
    .footer {
        text-align: center;
        padding: 20px;
        color: #66777F;
        font-size: 12px;
    }
    .metric-container {
        background: #1A1F2E;
        border-radius: 8px;
        padding: 12px 16px;
        text-align: center;
    }
    .metric-label {
        font-size: 11px;
        color: #8899A6;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 18px;
        font-weight: 600;
        color: #FFFFFF;
        margin-top: 4px;
    }
    .quick-btn {
        background: #1A1F2E;
        border: 1px solid #2D3748;
        border-radius: 8px;
        padding: 10px 16px;
        color: #E2E8F0;
        cursor: pointer;
        transition: all 0.2s;
        font-size: 13px;
        text-align: left;
    }
    .quick-btn:hover {
        background: #2D3748;
        border-color: #0066CC;
    }
    .auth-badge {
        background: #1A4731;
        color: #4ADE80;
        padding: 4px 12px;
        border-radius: 16px;
        font-size: 12px;
        display: inline-block;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="auth-badge">✓ Authorized Access</div>', unsafe_allow_html=True)
st.markdown('<div class="auth-badge">✓ Authorized Access</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="header-title">📊 OSL Research AI</div>', unsafe_allow_html=True
)
st.markdown(
    '<div class="header-subtitle">Market Intelligence · Research Signals · AI-Powered Analysis</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="header-demo">Powered by OSL Research Infrastructure | Demo</div>',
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

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(
        f"""
    <div class="metric-container">
        <div class="metric-label">BTC Price</div>
        <div class="metric-value">$67,420</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        f"""
    <div class="metric-container">
        <div class="metric-label">Fear & Greed</div>
        <div class="metric-value">{fg_value}</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        f"""
    <div class="metric-container">
        <div class="metric-label">Funding Rate</div>
        <div class="metric-value">{funding_rate:.3f}%</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
with col4:
    st.markdown(
        f"""
    <div class="metric-container">
        <div class="metric-label">MVRV</div>
        <div class="metric-value">{mvrv}</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

st.markdown("---")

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

st.markdown("---")
st.markdown(
    '<div class="footer">OSL Research AI Infrastructure | Demo v1 | Not investment advice</div>',
    unsafe_allow_html=True,
)
