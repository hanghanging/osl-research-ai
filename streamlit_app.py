import streamlit as st
import os
import time
import requests
from datetime import datetime, timezone
from agent.analyst import OSLAnalyst

st.set_page_config(
    page_title="OSL Research Terminal",
    page_icon="⬛",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ─── LANGUAGE PACK ─────────────────────────────────────────────────────────────
LANG = {
    "zh": {
        "boot": [
            "连接市场数据源",
            "同步衍生品信号",
            "加载链上情报",
            "验证授权等级",
            "欢迎进入 OSL RESEARCH TERMINAL",
        ],
        "brand_top": "OSL · RESEARCH",
        "brand_sub": "市场情报  ·  研究信号  ·  风险预警",
        "auth_title": "INTELLIGENCE TERMINAL",
        "auth_prompt": "访问码",
        "auth_placeholder": "████████",
        "auth_submit": "进入",
        "auth_error": "访问码无效 — 请联系您的 OSL Research 客户经理",
        "auth_footer": "仅限授权用户访问",
        "authorized": "AUTHORIZED",
        "thinking": "分析中...",
        "input_placeholder": "输入您的市场问题...",
        "input_label": "提交",
        "sys_output": "SYSTEM OUTPUT",
        "footer": "OSL RESEARCH TERMINAL  ·  DEMO v1  ·  本报告不构成投资建议",
    },
    "en": {
        "boot": [
            "CONNECTING TO MARKET FEEDS",
            "SYNCHRONIZING DERIVATIVES SIGNALS",
            "LOADING ONCHAIN INTELLIGENCE",
            "VERIFYING CLEARANCE LEVEL",
            "WELCOME TO OSL RESEARCH TERMINAL",
        ],
        "brand_top": "OSL · RESEARCH",
        "brand_sub": "Market Intelligence  ·  Research Signals  ·  Risk Hooks",
        "auth_title": "INTELLIGENCE TERMINAL",
        "auth_prompt": "ACCESS CODE",
        "auth_placeholder": "████████",
        "auth_submit": "ENTER",
        "auth_error": "INVALID ACCESS CODE — CONTACT YOUR OSL RESEARCH REPRESENTATIVE",
        "auth_footer": "RESTRICTED ACCESS · AUTHORIZED USERS ONLY",
        "authorized": "AUTHORIZED",
        "thinking": "ANALYZING...",
        "input_placeholder": "Enter your market query...",
        "input_label": "SUBMIT",
        "sys_output": "SYSTEM OUTPUT",
        "footer": "OSL RESEARCH TERMINAL  ·  DEMO v1  ·  NOT INVESTMENT ADVICE",
    },
    "yue": {
        "boot": [
            "連接市場數據源",
            "同步衍生品信號",
            "加載鏈上情報",
            "驗證授權等級",
            "歡迎進入 OSL RESEARCH TERMINAL",
        ],
        "brand_top": "OSL · RESEARCH",
        "brand_sub": "市場情報  ·  研究信號  ·  風險預警",
        "auth_title": "INTELLIGENCE TERMINAL",
        "auth_prompt": "訪問碼",
        "auth_placeholder": "████████",
        "auth_submit": "進入",
        "auth_error": "訪問碼無效 — 請聯絡您嘅 OSL Research 客戶經理",
        "auth_footer": "僅限授權用戶訪問",
        "authorized": "AUTHORIZED",
        "thinking": "分析緊...",
        "input_placeholder": "輸入你嘅市場問題...",
        "input_label": "提交",
        "sys_output": "SYSTEM OUTPUT",
        "footer": "OSL RESEARCH TERMINAL  ·  DEMO v1  ·  本報告唔構成投資建議",
    },
}

# ─── ACCESS CODES ──────────────────────────────────────────────────────────────
try:
    valid_codes = list(st.secrets["access_codes"])
except Exception:
    valid_codes = ["OSL2026", "RESEARCH01", "ADAM2026"]

# ─── SESSION STATE ─────────────────────────────────────────────────────────────
for k, v in [
    ("authenticated", False),
    ("boot_done", False),
    ("lang", "zh"),
    ("messages", []),
]:
    if k not in st.session_state:
        st.session_state[k] = v

# Force analyst re-init if a better provider key is now available
if "analyst" in st.session_state:
    _current_provider = getattr(st.session_state.analyst, "provider", None)
    _has_or  = bool(os.environ.get("OPENROUTER_API_KEY"))
    _has_gem = bool(os.environ.get("GOOGLE_API_KEY"))
    if (_has_or and _current_provider != "OPENROUTER") or        (_has_gem and not _has_or and _current_provider not in ("GEMINI", "OPENROUTER")):
        del st.session_state["analyst"]

if "analyst" not in st.session_state:
    # Inject API keys from Streamlit secrets if available
    import os
    for k in ["GROQ_API_KEY", "OPENAI_API_KEY"]:
        try:
            if k in st.secrets and not os.environ.get(k):
                os.environ[k] = st.secrets[k]
        except Exception:
            pass
    st.session_state.analyst = OSLAnalyst()

t = LANG[st.session_state.lang]

# ─── GLOBAL CSS + MATRIX RAIN ──────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');

*, *::before, *::after { box-sizing: border-box; }
html, body, .stApp { background: #000 !important; color: #00FF41 !important; }
.stApp { font-family: 'Share Tech Mono', 'Courier New', monospace !important; }
#MainMenu, footer, header, .stDeployButton { display: none !important; }
.block-container { padding: 2.5rem 2rem 5rem 2rem !important; max-width: 800px !important; }

/* Scanline overlay — cyberpunk CRT effect */
.stApp::after {
    content:'';position:fixed;top:0;left:0;width:100vw;height:100vh;
    background: repeating-linear-gradient(
        0deg,
        transparent,transparent 2px,
        rgba(0,255,65,0.015) 2px,rgba(0,255,65,0.015) 4px
    );
    pointer-events:none;z-index:9999;
}

/* Neon glow on key text */
@keyframes glow {
    0%,100% { text-shadow: 0 0 6px #00FF41, 0 0 12px #00FF41; }
    50%      { text-shadow: 0 0 2px #00FF41, 0 0 6px #00FF41; }
}
@keyframes flicker {
    0%,95%,100% { opacity:1; }
    96%,98% { opacity:.7; }
}

/* Matrix rain */
#mx { position:fixed;top:0;left:0;width:100vw;height:100vh;z-index:0;pointer-events:none;opacity:.05; }

/* Auth page */
.auth-outer {
    display:flex;flex-direction:column;align-items:center;
    justify-content:center;min-height:80vh;gap:0;
}
.auth-brand { font-size:15px;letter-spacing:6px;color:#00FF41;opacity:.4;margin-bottom:40px; }
.auth-title { font-size:16px;letter-spacing:5px;color:#00FF41;opacity:.7;margin-bottom:56px; }
.auth-label { font-size:13px;letter-spacing:3px;color:#555;margin-bottom:8px; }
.auth-foot  { margin-top:52px;font-size:11px;letter-spacing:3px;color:#1a1a1a; }

/* Top bar */
.top-bar {
    display:grid;grid-template-columns:1fr auto;
    align-items:end;
    border-bottom:1px solid #00FF41;
    padding-bottom:14px;margin-bottom:20px;
}
.brand-line-1 { font-size:13px;letter-spacing:5px;color:#00FF41;opacity:.45;margin-bottom:6px; }
.brand-line-2 {
    font-size:20px;letter-spacing:3px;color:#00FF41;opacity:.9;
    animation: glow 4s ease-in-out infinite, flicker 8s infinite;
}

/* Lang buttons — flush right, uniform width */
.lang-row { display:flex;gap:6px;align-items:center;justify-content:flex-end; }

/* Status bar */
.status-bar {
    display:flex;align-items:center;gap:12px;
    font-size:12px;letter-spacing:2px;color:#00FF41;opacity:.4;
    margin-bottom:18px;
}
.dot { width:5px;height:5px;border-radius:50%;background:#00FF41;
       animation:pulse 2s infinite;display:inline-block; }
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.2;transform:scale(.7)}}

/* Metric grid — cyberpunk neon border glow */
.mgrid {
    display:grid;grid-template-columns:repeat(4,1fr);
    gap:1px;background:#0d0d0d;
    border:1px solid #0d0d0d;
    margin-bottom:22px;
    box-shadow: 0 0 24px rgba(0,255,65,0.04);
}
.mcell { background:#000;padding:18px 20px; }
.mlabel { font-size:11px;letter-spacing:3px;color:#2a2a2a;margin-bottom:7px; }
.mval  { font-size:24px;color:#00FF41; }
.mval.red { color:#FF3333; }
.mval.dim { color:#555; }
.msub  { font-size:11px;letter-spacing:1px;color:#333;margin-top:4px; }

/* Chat messages */
.msg-u {
    border-left:2px solid #1a1a1a;padding:10px 16px;
    margin-bottom:8px;font-size:15px;color:#555;
}
.msg-u::before { content:"> ";color:#333; }
.msg-a {
    border-left:2px solid #00FF41;padding:12px 16px;
    margin-bottom:20px;font-size:15px;color:#00FF41;
    white-space:pre-wrap;line-height:1.8;
    box-shadow: -4px 0 16px rgba(0,255,65,0.1);
}
.sysout {
    font-size:10px;letter-spacing:2px;color:#0a2a0a;
    margin-bottom:10px;display:block;
}

/* Input — centered, cyberpunk bracket decoration */
div[data-testid="stChatInput"] > div {
    background:#000 !important;border:0 !important;
    border-bottom:1px solid #00FF41 !important;border-radius:0 !important;
    box-shadow: 0 2px 16px rgba(0,255,65,0.08);
}
div[data-testid="stChatInput"] textarea {
    background:#000 !important;color:#00FF41 !important;
    font-family:'Share Tech Mono',monospace !important;
    font-size:16px !important;caret-color:#00FF41;
    padding-left: 8px !important;
}
div[data-testid="stChatInput"] button { color:#00FF41 !important;background:transparent !important; }

/* Chat message containers */
div[data-testid="stChatMessage"] { background:transparent !important;padding:0 !important; }
div[data-testid="stChatMessageContent"] { background:transparent !important;border:none !important;padding:0 !important; }

/* ── Lang switcher: segmented control ── */
.stButton > button {
    background: #000 !important;
    border: 1px solid #1a1a1a !important;
    color: #333 !important;
    border-radius: 0 !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 11px !important;
    letter-spacing: 2px !important;
    padding: 6px 0 !important;
    width: 100% !important;
    transition: all .15s !important;
    margin: 0 !important;
}
.stButton > button:hover {
    border-color: #00FF41 !important;
    color: #00FF41 !important;
    background: #0a1a0a !important;
}
    background:transparent !important;border:1px solid #1a1a1a !important;
    color:#444 !important;border-radius:0 !important;
    font-family:'Share Tech Mono',monospace !important;
    font-size:12px !important;letter-spacing:2px !important;
    padding:7px 12px !important;transition:all .15s !important;
    width:100% !important;
}
.stButton > button:hover { border-color:#00FF41 !important;color:#00FF41 !important; }

/* Submit button — slightly more prominent */
div[data-testid="stForm"] .stButton > button {
    border-color: #00FF41 !important;
    color: #00FF41 !important;
    letter-spacing: 3px !important;
    font-size: 12px !important;
}
.stTextInput > div > div > input {
    background:#000 !important;border:0 !important;
    border-bottom:1px solid #00FF41 !important;border-radius:0 !important;
    color:#00FF41 !important;font-family:'Share Tech Mono',monospace !important;
    font-size:16px !important;caret-color:#00FF41;padding:12px 8px !important;
    box-shadow: 0 2px 16px rgba(0,255,65,0.07);
}
.stTextInput > div > div > input:focus { border-bottom-color:#00FF41 !important; }
.stTextInput > div > div > input::placeholder { color:#1f1f1f !important; }

/* Footer */
.term-foot {
    border-top:1px solid #0a0a0a;margin-top:28px;
    padding-top:10px;font-size:11px;letter-spacing:2px;
    color:#333;text-align:center;
}

/* Scrollbar */
::-webkit-scrollbar{width:3px}
::-webkit-scrollbar-track{background:#000}
::-webkit-scrollbar-thumb{background:#1a1a1a}
::-webkit-scrollbar-thumb:hover{background:#00FF41}

/* Spinner */
.stSpinner > div { border-top-color:#00FF41 !important; }
</style>

<canvas id="mx"></canvas>
<script>
(function(){
    var c=document.getElementById("mx");
    if(!c)return;
    var x=c.getContext("2d");
    function resize(){c.width=window.innerWidth;c.height=window.innerHeight;}
    resize();
    window.addEventListener("resize",resize);
    var cols=Math.floor(c.width/16),drops=[];
    for(var i=0;i<cols;i++)drops[i]=Math.random()*c.height/16;
    var ch="01アイウエオカキクサシスセタチツテナニヌネハヒフヘマミムメ";
    setInterval(function(){
        x.fillStyle="rgba(0,0,0,0.05)";
        x.fillRect(0,0,c.width,c.height);
        x.fillStyle="#00FF41";x.font="13px monospace";
        drops.forEach(function(y,i){
            x.fillText(ch[Math.floor(Math.random()*ch.length)],i*16,y*16);
            if(y*16>c.height&&Math.random()>.975)drops[i]=0;
            drops[i]++;
        });
    },55);
})();
</script>
""", unsafe_allow_html=True)

# ─── AUTH PAGE ─────────────────────────────────────────────────────────────────
if not st.session_state.authenticated:
    st.markdown('<div class="auth-outer">', unsafe_allow_html=True)
    st.markdown(f'<div class="auth-brand">{t["brand_top"]}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="auth-title">{t["auth_title"]}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="auth-label">{t["auth_prompt"]}</div>', unsafe_allow_html=True)

    with st.form("auth_form", clear_on_submit=True):
        code = st.text_input("", type="password", placeholder=t["auth_placeholder"], label_visibility="collapsed")
        submitted = st.form_submit_button(t["auth_submit"])

    if submitted:
        if code in valid_codes:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.markdown(
                f'<div style="color:#FF3333;font-size:10px;letter-spacing:2px;margin-top:10px">'
                f'{t["auth_error"]}</div>',
                unsafe_allow_html=True,
            )

    st.markdown(f'<div class="auth-foot">{t["auth_footer"]}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# ─── BOOT SEQUENCE ─────────────────────────────────────────────────────────────
if not st.session_state.boot_done:
    ph = st.empty()
    lines = t["boot"]
    for i in range(len(lines)):
        rendered = ""
        for j in range(i + 1):
            if j < len(lines) - 1:
                rendered += f"> {lines[j]}  .........[OK]<br>"
            else:
                rendered += f"> {lines[j]}<span style='animation:blink 1s infinite'>█</span>"
        ph.markdown(
            f'<div style="font-family:\'Share Tech Mono\',monospace;color:#00FF41;'
            f'padding:80px 0;min-height:260px;font-size:13px;line-height:2.2;">'
            f'{rendered}</div>'
            f'<style>@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:0}}}}</style>',
            unsafe_allow_html=True,
        )
        time.sleep(0.45)
    time.sleep(0.7)
    st.session_state.boot_done = True
    ph.empty()
    st.rerun()

# ─── LIVE BTC PRICE ────────────────────────────────────────────────────────────
@st.cache_data(ttl=30)
def get_btc_price():
    # Try CoinGecko first (no API key, no geo-block)
    try:
        r = requests.get(
            "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd",
            timeout=8,
        )
        price = r.json()["bitcoin"]["usd"]
        return f"${price:,.0f}"
    except Exception:
        pass
    # Fallback: Coinbase
    try:
        r = requests.get(
            "https://api.coinbase.com/v2/prices/BTC-USD/spot", timeout=8
        )
        price = float(r.json()["data"]["amount"])
        return f"${price:,.0f}"
    except Exception:
        return "N/A"

# ─── MAIN TERMINAL ─────────────────────────────────────────────────────────────

# Top bar: brand (left) + lang switcher (right)
col_left, col_right = st.columns([3, 1])

with col_left:
    st.markdown(
        f'<div class="brand-line-1">{t["brand_top"]}</div>'
        f'<div class="brand-line-2">{t["brand_sub"]}</div>',
        unsafe_allow_html=True,
    )

with col_right:
    lc1, lc2, lc3 = st.columns([1, 1, 1])
    with lc1:
        if st.button("中文", key="l_zh"):
            st.session_state.lang = "zh"; st.rerun()
    with lc2:
        if st.button("EN", key="l_en"):
            st.session_state.lang = "en"; st.rerun()
    with lc3:
        if st.button("粵語", key="l_yue"):
            st.session_state.lang = "yue"; st.rerun()

st.markdown('<div style="border-bottom:1px solid #00FF41;margin:14px 0 18px 0"></div>', unsafe_allow_html=True)

# Status bar + LLM mode indicator
now_utc = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
provider = getattr(st.session_state.analyst, "provider", None)
llm_mode = f"LLM · {provider}" if provider else ("LLM · ON" if st.session_state.analyst.llm_available else "RULE ENGINE")
llm_color = "#00BFFF" if provider == "GEMINI" else ("#00FF41" if st.session_state.analyst.llm_available else "#FF6600")
st.markdown(
    f'<div class="status-bar">'
    f'<span class="dot"></span>'
    f'<span>LIVE</span><span>·</span>'
    f'<span>MARKET DATA SYNCED</span><span>·</span>'
    f'<span>{now_utc}</span><span>·</span>'
    f'<span style="color:{llm_color}">{llm_mode}</span><span>·</span>'
    f'<span>{t["authorized"]}</span>'
    f'</div>',
    unsafe_allow_html=True,
)

# Metrics — full 20+ factor pull
@st.cache_data(ttl=60)
def _load_market_data():
    try:
        from data.market_data import get_full_market_data
        return get_full_market_data()
    except Exception:
        return None

with st.spinner(""):
    market_data = _load_market_data()

# Extract display values
_raw = (market_data or {}).get("raw", {})
_fg   = (_raw.get("fear_greed") or {})
_fund = (_raw.get("funding") or {})
_dvol = (_raw.get("dvol") or {})
_mvrv = (_raw.get("mvrv") or {})
_mac  = (_raw.get("macro") or {})
_pri  = (_raw.get("prices") or {})
_fetched_at = (market_data or {}).get("fetched_at", "--")

fg_val   = _fg.get("current", "--")
fg_cls   = _fg.get("label", "")
fg_hist  = _fg.get("history", [])
fg_prev  = fg_hist[1]["value"] if len(fg_hist) > 1 else None
funding  = _fund.get("current") or 0
fund_hist = _fund.get("history", [])
fund_prev = fund_hist[-2]["rate"] if len(fund_hist) >= 2 else None
dvol_v   = _dvol.get("current") or "--"
dvol_avg = _dvol.get("avg30") or "--"
mvrv_v   = _mvrv.get("current") or "--"
mvrv_hist = (_raw.get("mvrv") or {}).get("history", [])
mvrv_prev = mvrv_hist[-2]["mvrv"] if len(mvrv_hist) >= 2 else None
dxy_cur  = ((_mac.get("dxy") or {}).get("current"))
dxy_prev = ((_mac.get("dxy") or {}).get("prev"))
vix_cur  = ((_mac.get("vix") or {}).get("current"))
vix_prev = ((_mac.get("vix") or {}).get("prev"))
cb_prem  = _pri.get("premium_pct") or 0
btc_px   = get_btc_price()

def _c(val, lo=30, hi=70):
    try:
        v = float(val)
        return "red" if v <= lo else ("" if v >= hi else "dim")
    except: return "dim"

def _arrow(cur, prev):
    """Returns trend arrow + delta string"""
    try:
        c, p = float(cur), float(prev)
        d = c - p
        if abs(d) < 0.001 * max(abs(c), 1): return ""
        arrow = "▲" if d > 0 else "▼"
        color = "green" if d > 0 else "red"
        return f'<span style="color:{color};font-size:11px"> {arrow}</span>'
    except: return ""

fg_arrow   = _arrow(fg_val, fg_prev) if fg_prev else ""
fund_arrow = _arrow(funding, fund_prev) if fund_prev is not None else ""
mvrv_arrow = _arrow(mvrv_v, mvrv_prev) if mvrv_prev else ""
dxy_arrow  = _arrow(dxy_cur, dxy_prev) if dxy_prev else ""
vix_arrow  = _arrow(vix_cur, vix_prev) if vix_prev else ""

fg_color   = _c(fg_val)
fund_color = "red" if funding > 0.05 else ("dim" if abs(funding) < 0.005 else "")
mvrv_color = "red" if mvrv_v != "--" and float(mvrv_v) > 3.5 else ""
dvol_color = "red" if dvol_v != "--" and float(dvol_v) > 70 else ""
dxy_color  = "red" if dxy_cur and float(dxy_cur) > 104 else ""
vix_color  = "red" if vix_cur and float(vix_cur) > 25 else ""
prem_color = "" if cb_prem > 0.05 else ("red" if cb_prem < -0.1 else "dim")

dxy_disp  = f"{float(dxy_cur):.2f}" if dxy_cur else "--"
vix_disp  = f"{float(vix_cur):.1f}" if vix_cur else "--"
mvrv_disp = f"{float(mvrv_v):.2f}" if mvrv_v != "--" else "--"
dvol_disp = f"{float(dvol_v):.0f}" if dvol_v != "--" else "--"

st.markdown(f"""
<div class="mgrid">
  <div class="mcell"><div class="mlabel">BTC / USD</div><div class="mval">{btc_px}</div><div class="msub">SPOT</div></div>
  <div class="mcell"><div class="mlabel">FEAR &amp; GREED</div><div class="mval {fg_color}">{fg_val}{fg_arrow}</div><div class="msub">{fg_cls.upper()}</div></div>
  <div class="mcell"><div class="mlabel">FUNDING RATE</div><div class="mval {fund_color}">{funding:+.4f}%{fund_arrow}</div><div class="msub">PERP</div></div>
  <div class="mcell"><div class="mlabel">MVRV RATIO</div><div class="mval {mvrv_color}">{mvrv_disp}{mvrv_arrow}</div><div class="msub">ON-CHAIN</div></div>
</div>
<div class="mgrid" style="margin-top:8px">
  <div class="mcell"><div class="mlabel">DXY</div><div class="mval {dxy_color}">{dxy_disp}{dxy_arrow}</div><div class="msub">US DOLLAR</div></div>
  <div class="mcell"><div class="mlabel">VIX</div><div class="mval {vix_color}">{vix_disp}{vix_arrow}</div><div class="msub">FEAR INDEX</div></div>
  <div class="mcell"><div class="mlabel">DVOL</div><div class="mval {dvol_color}">{dvol_disp}</div><div class="msub">30D AVG {dvol_avg if dvol_avg != "--" else "--"}</div></div>
  <div class="mcell"><div class="mlabel">CB PREMIUM</div><div class="mval {prem_color}">{cb_prem:+.3f}%</div><div class="msub">US DEMAND</div></div>
</div>
<div style="text-align:right;font-size:10px;color:#333;margin-top:2px;font-family:'Share Tech Mono',monospace;">
  DATA REFRESHED {_fetched_at} · AUTO-REFRESH 60s
</div>
""", unsafe_allow_html=True)

# ── Position context sidebar ──
with st.sidebar:
    st.markdown('<div style="font-family:monospace;color:#00FF41;font-size:12px;margin-bottom:8px">▸ 持倉上下文</div>', unsafe_allow_html=True)
    position_ctx = st.text_area(
        "輸入你的持倉（可選）",
        placeholder="例：多 2 BTC 均價 $65,000，止損 $61,000，目標 $72,000",
        height=100,
        key="position_ctx",
        label_visibility="collapsed"
    )
    st.markdown('<div style="font-family:monospace;color:#555;font-size:10px">AI 回答時會考慮你的持倉</div>', unsafe_allow_html=True)

# Store market_data in session for analyst
st.session_state["market_data"] = market_data

# Input — st.chat_input for continuous conversation
lang_hint = ""
if st.session_state.lang == "en":
    lang_hint = " (Please respond in English)"
elif st.session_state.lang == "yue":
    lang_hint = " (請用廣東話粵語回答)"

# Chat history
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="msg-u">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div class="msg-a">'
            f'<span class="sysout">{t["sys_output"]} ──────────────────────</span>'
            f'{msg["content"]}'
            f'</div>',
            unsafe_allow_html=True,
        )

prompt = st.chat_input(t["input_placeholder"])
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.markdown(f'<div class="msg-u">{prompt}</div>', unsafe_allow_html=True)
    history = [m for m in st.session_state.messages[:-1]]
    pos_ctx = st.session_state.get("position_ctx", "")

    # Streaming response
    try:
        header_html = f'<div class="msg-a"><span class="sysout">{t["sys_output"]} ──────────────────────</span><br>'
        st.markdown(header_html, unsafe_allow_html=True)
        response_container = st.empty()
        collected = ""
        for token in st.session_state.analyst.ask_stream(prompt + lang_hint, history=history, position_context=pos_ctx):
            collected += token
            response_container.markdown(
                f'<div style="color:#ccc;font-size:15px;line-height:1.6;white-space:pre-wrap">{collected}▌</div>',
                unsafe_allow_html=True
            )
        response_container.markdown(
            f'<div style="color:#ccc;font-size:15px;line-height:1.6;white-space:pre-wrap">{collected}</div>',
            unsafe_allow_html=True
        )
        st.markdown('</div>', unsafe_allow_html=True)
        response = collected if collected else "⚠️ 未獲得回答，請重試"
    except Exception as e:
        response = f"⚠️ 出错了：{str(e)[:120]}"
        st.markdown(f'<div class="msg-a">{response}</div>', unsafe_allow_html=True)

    st.session_state.messages.append({"role": "assistant", "content": response})


# Footer
st.markdown(f'<div class="term-foot">{t["footer"]}</div>', unsafe_allow_html=True)
