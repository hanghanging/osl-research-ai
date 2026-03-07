import streamlit as st
import time
from agent.analyst import OSLAnalyst, get_market_signal_summary

st.set_page_config(page_title="OSL Research AI", page_icon="📊", layout="centered")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "lang" not in st.session_state:
    st.session_state["lang"] = "zh"

LANG = {
    "zh": {
        "brand": "OSL RESEARCH",
        "title": "OSL Research AI",
        "subtitle": "市场情报 · 研究信号 · 风险预警",
        "demo_tag": "Demo v1 — 仅限内部使用",
        "auth_tag": "OSL RESEARCH",
        "auth_title": "机构级市场智能系统",
        "auth_subtitle": "受限访问 · 仅授权用户",
        "auth_input_label": "访问码",
        "auth_input_placeholder": "请输入您的访问码",
        "auth_submit": "提交",
        "auth_error": "访问码无效，请联系您的 OSL Research 客户经理",
        "auth_footer": "本平台仅限受邀用户访问",
        "authorized": "✓ 已授权访问",
        "quick_q1": "BTC 现在该看多还是看空？",
        "quick_q2": "当前市场结构如何？",
        "quick_q3": "有哪些主要风险信号？",
        "input_placeholder": "输入您的市场问题...",
        "thinking": "正在分析市场数据...",
        "footer": "OSL Research AI | Demo v1 — 本报告不构成投资建议",
        "last_updated": "最后更新",
        "signal_labels": {
            "BULLISH": "看多",
            "BEARISH": "看空",
            "NEUTRAL": "中性",
        },
    },
    "en": {
        "brand": "OSL RESEARCH",
        "title": "OSL Research AI",
        "subtitle": "Market Intelligence · Research Signals · Risk Hooks",
        "demo_tag": "Demo v1 — Internal Use Only",
        "auth_tag": "OSL RESEARCH",
        "auth_title": "Institutional Market Intelligence",
        "auth_subtitle": "Restricted Access · Authorized Users Only",
        "auth_input_label": "Access Code",
        "auth_input_placeholder": "Enter your access code",
        "auth_submit": "SUBMIT",
        "auth_error": "Invalid access code. Contact your OSL Research representative.",
        "auth_footer": "This platform is restricted to invited users only.",
        "authorized": "✓ AUTHORIZED",
        "quick_q1": "Is BTC bullish or bearish right now?",
        "quick_q2": "What is the current market structure?",
        "quick_q3": "What are the key risk signals?",
        "input_placeholder": "Ask a market intelligence question...",
        "thinking": "Analyzing market data...",
        "footer": "OSL Research AI | Demo v1 — Not investment advice",
        "last_updated": "Last Updated",
        "signal_labels": {
            "BULLISH": "BULLISH",
            "BEARISH": "BEARISH",
            "NEUTRAL": "NEUTRAL",
        },
    },
    "yue": {
        "brand": "OSL RESEARCH",
        "title": "OSL Research AI",
        "subtitle": "市場情報 · 研究信號 · 風險預警",
        "demo_tag": "Demo v1 — 僅限內部使用",
        "auth_tag": "OSL RESEARCH",
        "auth_title": "機構級市場智能系統",
        "auth_subtitle": "限制訪問 · 僅授權用戶",
        "auth_input_label": "訪問碼",
        "auth_input_placeholder": "請輸入您嘅訪問碼",
        "auth_submit": "提交",
        "auth_error": "訪問碼無效，請聯絡您嘅 OSL Research 客戶經理",
        "auth_footer": "本平台僅限受邀用戶訪問",
        "authorized": "✓ 已授權訪問",
        "quick_q1": "BTC 宜家應該睇好定睇淡？",
        "quick_q2": "而家市場結構點樣？",
        "quick_q3": "有咩主要風險信號？",
        "input_placeholder": "輸入你嘅市場問題...",
        "thinking": "緊係分析緊市場數據...",
        "footer": "OSL Research AI | Demo v1 — 本報告唔構成投資建議",
        "last_updated": "最後更新",
        "signal_labels": {
            "BULLISH": "睇好",
            "BEARISH": "睇淡",
            "NEUTRAL": "中性",
        },
    },
}

t = LANG[st.session_state.get("lang", "zh")]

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
    
    .lang-btn {
        background: #1A1A1A;
        border: 1px solid #2A2A2A;
        color: #888888;
        padding: 4px 12px;
        border-radius: 4px;
        font-size: 11px;
        cursor: pointer;
        letter-spacing: 1px;
        font-weight: 600;
    }
    .lang-btn.active {
        border-color: #AAFF00;
        color: #AAFF00;
        background: #0F2A00;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.authenticated:
    col_auth_left, col_auth_right = st.columns([3, 1])
    with col_auth_left:
        st.markdown(
            f"""
            <div class="auth-container">
                <div class="auth-badge">{t["auth_tag"]}</div>
                <h1 class="auth-title">{t["auth_title"]}</h1>
                <p class="auth-subtitle">{t["auth_subtitle"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_auth_right:
        l_col1, l_col2, l_col3 = st.columns(3)
        with l_col1:
            if st.button("中文", key="lang_zh"):
                st.session_state["lang"] = "zh"
                st.rerun()
        with l_col2:
            if st.button("ENG", key="lang_en"):
                st.session_state["lang"] = "en"
                st.rerun()
        with l_col3:
            if st.button("粵語", key="lang_yue"):
                st.session_state["lang"] = "yue"
                st.rerun()

    with st.form("auth_form"):
        code_input = st.text_input(
            t["auth_input_label"],
            type="password",
            placeholder=t["auth_input_placeholder"],
        )
        submit_btn = st.form_submit_button(t["auth_submit"])

    if submit_btn:
        if code_input in valid_codes:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error(t["auth_error"])

    st.markdown(
        f'<div class="auth-footer">{t["auth_footer"]}</div>',
        unsafe_allow_html=True,
    )
    st.stop()

col_header_left, col_header_right = st.columns([3, 1])
with col_header_left:
    st.markdown(
        f"""
        <div class="osl-header">
            <div class="osl-logo">{t["brand"]}</div>
            <div class="osl-title">{t["title"]}</div>
            <div class="osl-subtitle">{t["subtitle"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_header_right:
    l_col1, l_col2, l_col3 = st.columns(3)
    with l_col1:
        if st.button("中文", key="lang_zh_main"):
            st.session_state["lang"] = "zh"
            st.rerun()
    with l_col2:
        if st.button("ENG", key="lang_en_main"):
            st.session_state["lang"] = "en"
            st.rerun()
    with l_col3:
        if st.button("粵語", key="lang_yue_main"):
            st.session_state["lang"] = "yue"
            st.rerun()

st.markdown(
    f'<span class="auth-badge">{t["authorized"]}</span>', unsafe_allow_html=True
)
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
    if st.button(f"📈 {t['quick_q1']}", key="btn1"):
        st.session_state.quick_question = t["quick_q1"]
with col_btn2:
    if st.button(f"🔍 {t['quick_q2']}", key="btn2"):
        st.session_state.quick_question = t["quick_q2"]
with col_btn3:
    if st.button(f"⚠️ {t['quick_q3']}", key="btn3"):
        st.session_state.quick_question = t["quick_q3"]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if "quick_question" in st.session_state:
    question = st.session_state.quick_question
    del st.session_state.quick_question
    st.chat_input(t["input_placeholder"], key="dynamic_input")

default_question = ""
if "quick_question" in st.session_state:
    default_question = st.session_state.quick_question
    del st.session_state.quick_question

prompt = st.chat_input(t["input_placeholder"])

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    lang = st.session_state.get("lang", "zh")
    lang_hint = ""
    if lang == "en":
        lang_hint = " (Please respond in English)"
    elif lang == "yue":
        lang_hint = " (請用廣東話粵語回答)"

    question_with_hint = prompt + lang_hint

    with st.chat_message("assistant"):
        with st.spinner(t["thinking"]):
            response = st.session_state.analyst.ask(question_with_hint)
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()

st.markdown("")
st.markdown(
    f'<div class="osl-footer">{t["footer"]}</div>',
    unsafe_allow_html=True,
)
