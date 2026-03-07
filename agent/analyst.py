"""
OSL Analyst - Natural Language Q&A Layer
Conversational AI for VIP market intelligence — powered by Groq / OpenAI / rule-based fallback
"""

import os
from typing import Optional, List, Dict

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

from mcp_server.tools.signal import generate_signal


VERDICT_MAP = {
    "BULLISH": ("短期看涨 / 中性偏多", "看涨"),
    "BEARISH": ("短期谨慎 / 中性偏空", "看跌"),
    "NEUTRAL": ("震荡整理 / 保持中性", "中性"),
}

SENTIMENT_MAP = {
    "Extreme Fear": ("极度恐慌", "历史上往往是逆向买入机会"),
    "Fear": ("恐慌", "市场情绪偏弱，可能存在低估机会"),
    "Neutral": ("中性", "市场情绪平稳，无明显偏向"),
    "Greed": ("贪婪", "市场情绪过热，需警惕回调风险"),
    "Extreme Greed": ("极度贪婪", "市场可能过热，回调风险增加"),
}

DERIVATIVES_INSIGHTS = {
    "high_funding": "高资金费率显示多头热情高涨，但需注意短期回调风险",
    "low_funding": "负资金费率暗示过度看空，可能存在反弹机会",
    "neutral": "资金费率处于中性区间，多空双方相对平衡",
    "heavy_long": "多头仓位过重，市场风险累积",
    "heavy_short": "空头仓位过重，可能触发空头回补推动反弹",
    "balanced": "多空仓位相对均衡",
}

ONCHAIN_INSIGHTS = {
    "low": "MVRV低于1.0是历史性买入机会，长期投资者处于亏损状态",
    "medium": "MVRV处于合理区间，长期持有者有适度盈利",
    "high": "MVRV偏高，长期投资者盈利显著，需关注回调风险",
    "very_high": "MVRV处于历史高位，回调风险较大",
}

OPTIONS_INSIGHTS = {
    "high": "高波动率(DVOL)通常伴随恐慌或市场过热",
    "low": "低波动率显示市场过于自满，可能酝酿变盘",
    "neutral": "波动率处于中性水平",
}


def _detect_topic(question: str) -> str:
    """Detect the topic/intent of the user's question"""
    q = question.lower().strip()

    # Greetings
    if any(k in q for k in ["你好", "hello", "hi", "嗨", "hey", "早", "哈喽", "你好啊",
                              "您好", "good morning", "good evening", "哈囉", "早晨", "你係咪"]):
        return "greeting"

    # Thanks / acknowledgment
    if any(k in q for k in ["谢谢", "感谢", "thank", "多谢", "好的谢谢", "明白了", "收到", "多謝", "唔該"]):
        return "thanks"

    # "Tell me more" / follow-up
    if any(k in q for k in ["继续", "详细", "展开", "更多", "tell me more", "elaborate",
                              "说说", "讲讲", "能不能", "再说", "繼續", "詳細", "講講", "多啲"]):
        return "followup"

    # Capabilities / intro
    if any(k in q for k in ["你能做什么", "你是谁", "what can you", "介绍", "功能",
                              "help", "你可以", "你係咩", "你識做咩"]):
        return "intro"

    # Market data topics
    if any(k in q for k in ["fear", "greed", "恐慌", "贪婪", "情绪", "sentiment", "恐懼", "貪婪", "情緒"]):
        return "fear_greed"
    if any(k in q for k in ["funding", "资金费率", "资金", "資金費率", "资金费", "fee"]):
        return "funding"
    if any(k in q for k in ["mvrv", "链上", "链上数据", "onchain", "on-chain", "鏈上"]):
        return "onchain"
    if any(k in q for k in ["dvol", "波动率", "期权", "options", "volatility", "vol", "波動率", "期權"]):
        return "options"
    if any(k in q for k in ["risk", "风险", "危险", "风险信号", "警告", "風險", "危險"]):
        return "risk"
    if any(k in q for k in ["bull", "bear", "看多", "看空", "做多", "做空", "方向", "趋势", "趨勢",
                              "睇好", "睇淡", "涨", "跌", "多头", "空头"]):
        return "direction"
    if any(k in q for k in ["entry", "入场", "买入", "买点", "时机", "entry point", "入場", "買入", "時機"]):
        return "entry"
    if any(k in q for k in ["summary", "overview", "总结", "总览", "概况", "briefing", "整体", "整體", "總結"]):
        return "overview"

    # Short/unclear question — treat as casual, don't dump market data
    if len(q) <= 6:
        return "casual"

    return "overview"


def rule_based_response(question: str, signal: dict) -> str:
    """Generate question-aware natural language response"""
    data = signal.get("data", {})
    verdict = signal.get("verdict", "NEUTRAL")
    score_raw = signal.get("score_raw", 0)
    score = signal.get("score", "0/10")
    confidence = signal.get("confidence", 0.5)
    reasoning = signal.get("reasoning", "")

    direction_cn, verdict_cn = VERDICT_MAP.get(verdict, ("震荡整理", "中性"))
    confidence_pct = confidence * 100

    fg = data.get("fear_greed", {})
    fg_value = fg.get("value", 50)
    fg_class = fg.get("value_classification", "Neutral")
    sentiment_label_cn, sentiment_insight = SENTIMENT_MAP.get(fg_class, ("中性", "市场情绪平稳"))

    derivs = data.get("derivatives", {})
    funding_rate = derivs.get("funding_rate", 0) * 100
    long_ratio = derivs.get("long_ratio", 0.5)

    if funding_rate > 0.01:
        deriv_insight = DERIVATIVES_INSIGHTS["high_funding"]
    elif funding_rate < -0.01:
        deriv_insight = DERIVATIVES_INSIGHTS["low_funding"]
    else:
        deriv_insight = DERIVATIVES_INSIGHTS["neutral"]

    onchain = data.get("onchain", {})
    mvrv = onchain.get("mvrv", 1.5)
    if mvrv < 1.0:
        onchain_insight = ONCHAIN_INSIGHTS["low"]
    elif mvrv < 1.5:
        onchain_insight = ONCHAIN_INSIGHTS["medium"]
    elif mvrv < 2.5:
        onchain_insight = ONCHAIN_INSIGHTS["high"]
    else:
        onchain_insight = ONCHAIN_INSIGHTS["very_high"]

    opts = data.get("options", {})
    dvol = opts.get("dvol", 50)
    if dvol >= 60:
        options_insight = OPTIONS_INSIGHTS["high"]
    elif dvol < 40:
        options_insight = OPTIONS_INSIGHTS["low"]
    else:
        options_insight = OPTIONS_INSIGHTS["neutral"]

    topic = _detect_topic(question)

    # ── Conversational intents ─────────────────────────────────────────────────

    if topic == "greeting":
        return f"""你好。我是 OSL Research 的市场分析助手，专为机构和 VIP 客户提供实时市场情报。

当前 BTC 市场综合信号：{verdict_cn}（评分 {score}）

你可以问我任何市场问题，例如：
· 现在 BTC 应该看多还是看空？
· 链上数据说明什么？
· 当前有哪些风险信号？
· 资金费率在什么水平？

有什么想了解的？"""

    if topic == "thanks":
        return f"明白。如果还有问题，随时问我。当前市场信号仍为{verdict_cn}（{score}）。"

    if topic == "followup":
        return f"""当然。当前市场数据：

• Fear & Greed：{fg_value}（{sentiment_label_cn}）—— {sentiment_insight}
• 资金费率：{funding_rate:.4f}% —— {deriv_insight}
• MVRV：{mvrv:.2f} —— {onchain_insight}
• DVOL：{dvol:.1f} —— {options_insight}

你想深入了解哪个方向？链上数据、衍生品、还是风险评估？"""

    if topic == "intro":
        return """我是 OSL Research Intelligence Terminal，专为 VIP 用户提供：

· 实时多维度市场信号分析（F&G / 资金费率 / MVRV / DVOL）
· 自然语言市场问答
· 风险扫描与预警
· 入场时机评估

直接问我任何关于 BTC 市场的问题。"""

    if topic == "casual":
        return f"有什么关于市场的问题可以问我。当前 BTC 信号：{verdict_cn}（{score}）。"

    if topic == "fear_greed":
        return f"""【市场情绪分析】

Fear & Greed 指数当前读数：{fg_value}（{sentiment_label_cn}）

{sentiment_insight}。

从历史数据看：
• 指数 < 20 时往往是逆向买入窗口
• 指数 > 80 时市场过热，回调概率上升
• 当前 {fg_value} 处于{"低位区间，有逆向机会" if fg_value < 35 else "高位区间，需保持警惕" if fg_value > 65 else "中性区间，方向不明"}

结合综合评分 {score}，当前市场偏向{verdict_cn}。

⚠️ 情绪指标是辅助工具，需结合其他信号综合判断。"""

    elif topic == "funding":
        long_pct = long_ratio * 100
        short_pct = (1 - long_ratio) * 100
        return f"""【衍生品 · 资金费率分析】

当前资金费率：{funding_rate:.4f}%
多空持仓比：多头 {long_pct:.1f}% / 空头 {short_pct:.1f}%

{deriv_insight}

资金费率解读：
• 正费率：多头支付空头 —— 多方主导，但高位需警惕清洗
• 负费率：空头支付多头 —— 市场悲观，可能存在反弹触发点
• 当前 {funding_rate:.4f}% 属于{"偏高，多头情绪过热" if funding_rate > 0.01 else "偏低/负值，空头主导" if funding_rate < -0.005 else "中性范围"}

{"多头仓位集中，爆仓风险在上行时需关注。" if long_ratio > 0.6 else "空头仓位集中，若价格上行可能引发空头回补行情。" if long_ratio < 0.4 else "多空相对均衡，短期方向不明。"}

⚠️ 以上分析不构成投资建议。"""

    elif topic == "onchain":
        return f"""【链上数据分析】

MVRV 比率：{mvrv:.2f}

{onchain_insight}

MVRV 含义：
• MVRV = 市值 / 已实现价值
• < 1.0：持有者平均亏损，历史底部区间
• 1.0 - 2.0：合理估值区间，长期持有者有适度盈利
• > 3.5：市场过热，历史上往往接近周期顶部

当前 MVRV {mvrv:.2f} 显示市场{"处于低估区间，历史上是机会区域" if mvrv < 1.0 else "估值合理，无明显极端信号" if mvrv < 2.0 else "偏高，需关注获利回吐压力" if mvrv < 3.5 else "处于历史高位，回调风险较大"}。

结合当前综合评分 {score}，链上信号{verdict_cn}。

⚠️ 链上数据反映长期趋势，短期价格波动需结合其他指标。"""

    elif topic == "options":
        return f"""【期权市场分析】

当前 DVOL（BTC 隐含波动率）：{dvol:.1f}

{options_insight}

DVOL 解读：
• DVOL > 80：市场高度不确定，常见于恐慌或重大事件前后
• DVOL 40-60：正常波动水平
• DVOL < 40：市场自满，往往是变盘前的平静

当前 {dvol:.1f} 显示市场{"处于高波动状态，短期存在剧烈波动风险" if dvol >= 60 else "波动较低，市场可能过于平静，变盘风险积聚" if dvol < 40 else "波动处于正常范围"}。

结合 Fear & Greed {fg_value}（{sentiment_label_cn}），整体市场情绪{verdict_cn}。

⚠️ 期权波动率是市场情绪的前瞻指标，不代表价格方向。"""

    elif topic == "risk":
        risks = []
        if fg_value > 75:
            risks.append(f"• 极度贪婪（F&G={fg_value}）：市场情绪过热，历史上往往先于回调出现")
        if fg_value < 20:
            risks.append(f"• 极度恐慌（F&G={fg_value}）：短期波动剧烈，流动性风险上升")
        if funding_rate > 0.02:
            risks.append(f"• 高资金费率（{funding_rate:.4f}%）：多头成本高企，爆仓连锁风险")
        if long_ratio > 0.65:
            risks.append(f"• 多头仓位过重（{long_ratio*100:.0f}%）：单边行情容易触发踩踏")
        if mvrv > 3.5:
            risks.append(f"• MVRV 过高（{mvrv:.2f}）：长期投资者获利丰厚，获利回吐压力大")
        if dvol > 70:
            risks.append(f"• 高波动率（DVOL={dvol:.1f}）：期权市场预期剧烈波动")

        if not risks:
            risk_text = "• 当前各项风险指标未见明显异常\n• 市场处于相对平衡状态\n• 主要关注宏观事件和流动性变化"
        else:
            risk_text = "\n".join(risks)

        return f"""【风险信号扫描】

综合评分：{score} | 方向：{verdict_cn} | 置信度：{confidence_pct:.0f}%

当前活跃风险信号：
{risk_text}

总体风险等级：{"🔴 高" if len(risks) >= 3 else "🟡 中等" if len(risks) >= 1 else "🟢 低"}

⚠️ 风险评估基于实时指标，不构成投资建议。"""

    elif topic == "entry":
        return f"""【入场时机分析】

综合评分：{score} | 信号：{verdict_cn} | 置信度：{confidence_pct:.0f}%

当前入场条件评估：
• 情绪面：F&G {fg_value}（{sentiment_label_cn}）—— {"情绪低迷，逆向机会窗口" if fg_value < 30 else "情绪中性，无明显优势" if fg_value < 60 else "情绪偏热，追高风险较大"}
• 资金面：资金费率 {funding_rate:.4f}% —— {deriv_insight}
• 估值面：MVRV {mvrv:.2f} —— {onchain_insight}

{"当前多项指标显示低估信号，历史上属于较好的入场区间，但需注意风险管理。" if score_raw < -2 else "当前指标显示市场偏热，追高入场需谨慎，建议等待回调机会。" if score_raw > 3 else "当前市场处于中性区间，无明显入场优势或劣势，建议等待更清晰的信号。"}

⚠️ 市场分析不代表入场建议，请结合自身风险承受能力决策。"""

    else:  # overview / direction / default
        reasoning_lines = [l.strip() for l in reasoning.split("\n") if l.strip() and "综合评分" not in l][:3]
        reasoning_text = "。".join(reasoning_lines) + "。" if reasoning_lines else "综合各维度数据分析。"

        return f"""【市场全景分析】

综合评分：{score} | 方向：{verdict_cn} | 置信度：{confidence_pct:.0f}%

核心数据：
• 市场情绪  F&G {fg_value}（{sentiment_label_cn}）
• 资金费率  {funding_rate:.4f}%
• 链上估值  MVRV {mvrv:.2f}
• 期权波动  DVOL {dvol:.1f}

分析逻辑：
{reasoning_text}

可以继续追问：
→ 「资金费率说明什么？」
→ 「当前有哪些风险信号？」
→ 「链上数据怎么看？」

⚠️ 以上分析不构成投资建议。"""


def get_market_signal_summary() -> dict:
    """Get real-time market signal data"""
    signal = generate_signal("BTCUSDT")
    return signal


class OSLAnalyst:
    """
    OSL Research Analyst — Conversational AI for VIP market intelligence
    Priority: Groq (free/fast) → OpenAI → rule-based fallback
    """

    SYSTEM_PROMPT = """You are an OSL Research analyst terminal — a real-time market intelligence system for institutional VIP clients.

HARD RULES — never break these:
1. ONLY discuss BTC market structure using the live data provided below. Do NOT discuss NFTs, altcoins, DeFi, or make generic crypto recommendations.
2. Every answer MUST reference at least one specific data point from the live feed (F&G index, funding rate, MVRV, DVOL, or the composite score).
3. You are NOT a general chatbot. You are a data-grounded analyst. If the user asks something outside market analysis (e.g. NFTs, price predictions beyond what the data supports), redirect them to what the data actually shows.
4. Match the user's language exactly — Chinese, English, or Cantonese.
5. Be direct and confident. No filler. No generic advice. No "it depends" without citing which specific data variable it depends on.
6. When asked about future outlook, frame it in terms of current signal direction + what would need to change — never fabricate price targets.

YOUR DATA TOOLKIT (always available, always cite these):
- Composite Signal: overall market direction verdict with score
- Fear & Greed Index (0-100): crowd sentiment
- Perpetual Funding Rate: long/short positioning pressure
- Open Interest: derivatives market size and trend
- Long/Short Ratio: positioning skew
- MVRV Ratio: on-chain valuation vs realized value
- DVOL: options-implied volatility
- Coinbase Premium: US institutional demand signal
- Stablecoin Supply: dry powder / liquidity flow
- DXY (US Dollar Index): macro headwind/tailwind
- 10Y / 2Y Treasury Yields + Yield Curve Spread
- VIX: traditional market fear gauge
- BTC-NASDAQ 30d Correlation: macro vs crypto-native drivers
- Active Addresses: on-chain network usage

PERSONA: Senior desk analyst at an institutional crypto firm. Sharp, data-first, zero tolerance for speculation without data backing.

ALWAYS end your response with a single line formatted exactly as:
`▸ 交易員摘要：[5-10字判斷]`
Example: `▸ 交易員摘要：謹慎觀望，等待方向確認`
Or in English: `▸ Trader Summary: Cautious — await confirmation`
Match the language of the user's question."""

    def __init__(self):
        self.client = None
        self.model = None
        self.llm_available = False
        self.provider = None

        # Priority 1: OpenRouter — google/gemma-3-27b (reliable free model, always returns content)
        or_key = os.environ.get("OPENROUTER_API_KEY")
        if or_key and OpenAI:
            try:
                self.client = OpenAI(
                    api_key=or_key,
                    base_url="https://openrouter.ai/api/v1",
                    default_headers={"HTTP-Referer": "https://osl-research-ai.streamlit.app", "X-Title": "OSL Research AI"}
                )
                self.model = "google/gemma-3-27b-it:free"
                self.fallback_model = "google/gemma-3-12b-it:free"
                self.llm_available = True
                self.provider = "OPENROUTER"
            except Exception:
                pass

        # Priority 2: Google Gemini 2.0 Flash
        if not self.llm_available:
            gemini_key = os.environ.get("GOOGLE_API_KEY")
            if gemini_key and OpenAI:
                try:
                    self.client = OpenAI(api_key=gemini_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
                    self.model = "gemini-2.0-flash"
                    self.llm_available = True
                    self.provider = "GEMINI"
                except Exception:
                    pass

        # Priority 3: Groq (Llama 3.3 70B)
        if not self.llm_available:
            groq_key = os.environ.get("GROQ_API_KEY")
            if groq_key and OpenAI:
                try:
                    self.client = OpenAI(api_key=groq_key, base_url="https://api.groq.com/openai/v1")
                    self.model = "llama-3.3-70b-versatile"
                    self.llm_available = True
                    self.provider = "GROQ"
                except Exception:
                    pass

        # Priority 4: OpenAI
        if not self.llm_available:
            openai_key = os.environ.get("OPENAI_API_KEY")
            if openai_key and OpenAI:
                try:
                    self.client = OpenAI(api_key=openai_key)
                    self.model = "gpt-4o-mini"
                    self.llm_available = True
                    self.provider = "OPENAI"
                except Exception:
                    pass

    def _build_market_context(self, market_data: dict) -> str:
        """Compact market context — minimise tokens while preserving all key data"""
        raw = market_data.get("raw", {})
        signals = market_data.get("signals", {})
        composite = market_data.get("composite", "NEUTRAL")
        note = market_data.get("composite_note", "")
        btc = market_data.get("btc_price", 0)

        fg    = (raw.get("fear_greed") or {})
        fund  = (raw.get("funding") or {})
        oi    = (raw.get("oi") or {})
        dvol  = (raw.get("dvol") or {})
        mvrv  = (raw.get("mvrv") or {})
        mac   = (raw.get("macro") or {})
        pri   = (raw.get("prices") or {})
        stb   = (raw.get("stablecoin") or {})
        ls    = (raw.get("ls_ratio") or {})
        corr  = raw.get("corr")

        def v(d, k, fmt=None):
            x = d.get(k) if d else None
            if x is None: return "N/A"
            return (fmt % x) if fmt else str(x)

        dxy = ((mac.get("dxy") or {}).get("current"))
        tnx = ((mac.get("tnx") or {}).get("current"))
        t2y = ((mac.get("tsy2y") or {}).get("current"))
        vix = ((mac.get("vix") or {}).get("current"))
        spd = f"{tnx-t2y:+.2f}%" if tnx and t2y else "N/A"

        # Extended factors
        fed   = (raw.get("fed") or {})
        fed_r = (fed.get("fed_rate") or {}).get("current")
        m2    = (fed.get("m2") or {}).get("current")
        btc_d = ((raw.get("btc_dom") or {}).get("btc_dom"))
        nvt_d = ((raw.get("nvt") or {}) or {})
        nvt_v = ((nvt_d.get("nvt") or {}).get("current")) if nvt_d else None
        oil_v = ((raw.get("oil") or {}).get("current"))
        news  = (raw.get("news") or {})
        news_headlines = news.get("headlines", [])[:5]
        etf   = (raw.get("etf") or {})

        sig_lines = " | ".join(f"{e} {k}:{ns.split(chr(32))[0]}" for k,(e,ns) in list(signals.items())[:8])

        # Format ETF summary
        etf_lines = []
        for ticker, edata in (etf or {}).items():
            if edata:
                ratio = edata.get("vol_vs_avg", 1.0)
                etf_lines.append(f"{ticker}:{ratio:.1f}x")
        etf_str = " ".join(etf_lines) if etf_lines else "N/A"

        # Format news
        news_str = " || ".join(h["title"][:60] for h in news_headlines) if news_headlines else "N/A"

        ctx = (
            f"[OSL RESEARCH {__import__('datetime').datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}]\n"
            f"BTC=${btc:,.0f} | Signal:{composite} {note}\n"
            f"F&G:{fg.get('current','N/A')}/100({fg.get('label','')[:4]}) | Fund:{(fund.get('current') or 0):+.4f}% | OI:{(oi.get('current_btc') or 0):,.0f}BTC | L/S:{ls.get('long_ratio',0.5)*100:.0f}%L\n"
            f"MVRV:{mvrv.get('current','N/A')} | DVOL:{dvol.get('current','N/A')}(30dAvg:{dvol.get('avg30','N/A')}) | CBprem:{pri.get('premium_pct',0):+.3f}% | NVT:{f'{nvt_v:.0f}' if nvt_v else 'N/A'}\n"
            f"Stable:${(stb.get('total',0) or 0)/1e9:.0f}B(WoW:{(stb.get('w_chg_pct',0) or 0):+.1f}%) | BTCdom:{f'{btc_d:.1f}%' if btc_d else 'N/A'} | BTC-NQ:{f'{corr:.2f}' if corr is not None else 'N/A'}\n"
            f"DXY:{f'{dxy:.2f}' if dxy else 'N/A'} | 10Y:{f'{tnx:.2f}%' if tnx else 'N/A'} | 2Y:{f'{t2y:.2f}%' if t2y else 'N/A'} | Spread:{spd} | VIX:{f'{vix:.1f}' if vix else 'N/A'} | Oil:${f'{oil_v:.1f}' if oil_v else 'N/A'}\n"
            f"FedRate:{f'{fed_r:.2f}%' if fed_r else 'N/A'} | M2:${f'{m2/1000:.1f}T' if m2 else 'N/A'} | ETF_vol:{etf_str}\n"
            f"News: {news_str}\n"
            f"Signals: {sig_lines}\n"
            f"[CITE THIS DATA ONLY. NO SPECULATION.]"
        )
        return ctx

    def _get_market_data(self):
        try:
            from data.market_data import get_full_market_data
            return get_full_market_data()
        except Exception:
            from mcp_server.tools.signal import generate_signal
            sig = generate_signal("BTCUSDT")
            d = sig.get("data", {})
            return {
                "raw": {"fear_greed": d.get("fear_greed"), "funding": {"current": d.get("derivatives", {}).get("funding_rate", 0) * 100}, "dvol": {"current": d.get("options", {}).get("dvol")}, "mvrv": {"current": d.get("onchain", {}).get("mvrv")}},
                "signals": {}, "composite": sig.get("verdict", "NEUTRAL"),
                "composite_note": sig.get("score", "0/10"), "btc_price": 0,
            }

    def _build_messages(self, question: str, market_ctx: str, history: List[Dict], position_context: str = "") -> list:
        sys_content = self.SYSTEM_PROMPT + "\n\n" + market_ctx
        if position_context:
            sys_content += f"\n\n[USER POSITION CONTEXT]\n{position_context}\n[Consider this position when answering]"
        messages = [{"role": "system", "content": sys_content}]
        for msg in history[-6:]:
            messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": question})
        return messages

    def ask(self, question: str, history: List[Dict] = None, position_context: str = "") -> str:
        market_data = self._get_market_data()
        market_ctx = self._build_market_context(market_data)
        if self.llm_available:
            return self._llm_response(question, market_data, market_ctx, history or [], position_context)
        else:
            from mcp_server.tools.signal import generate_signal
            return rule_based_response(question, generate_signal("BTCUSDT"))

    def ask_stream(self, question: str, history: List[Dict] = None, position_context: str = ""):
        """Generator: yields response tokens for streaming display"""
        market_data = self._get_market_data()
        market_ctx = self._build_market_context(market_data)
        if not self.llm_available:
            from mcp_server.tools.signal import generate_signal
            yield rule_based_response(question, generate_signal("BTCUSDT"))
            return
        messages = self._build_messages(question, market_ctx, history or [], position_context)
        models_to_try = [self.model]
        if hasattr(self, 'fallback_model') and self.fallback_model:
            models_to_try.append(self.fallback_model)
        import time as _t
        for attempt, model in enumerate(models_to_try):
            try:
                stream = self.client.chat.completions.create(
                    model=model, messages=messages, temperature=0.7,
                    max_tokens=500, stream=True,
                )
                collected = ""
                for chunk in stream:
                    delta = chunk.choices[0].delta.content if chunk.choices else None
                    if delta:
                        collected += delta
                        yield delta
                if collected:
                    return
            except Exception as e:
                err = str(e)
                if "rate_limit" in err.lower() or "429" in err:
                    if attempt < len(models_to_try) - 1:
                        _t.sleep(3); continue
                    yield f"\n⚠️ {self.provider or 'LLM'} 配額暫時到限，稍後重試。"
                    return
                if "404" in err and attempt < len(models_to_try) - 1:
                    continue
                yield f"\n⚠️ 服務暫時不可用，請稍後重試。"
                return

    def _llm_response(self, question: str, market_data: dict, market_ctx: str, history: List[Dict], position_context: str = "") -> str:
        """Get conversational response from LLM with full context"""
        messages = self._build_messages(question, market_ctx, history, position_context)

        import time as _time
        models_to_try = [self.model]
        if hasattr(self, 'fallback_model') and self.fallback_model:
            models_to_try.append(self.fallback_model)

        for attempt, model in enumerate(models_to_try):
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=500,
                )
                msg = response.choices[0].message
                # Handle thinking models that return content=None
                reply = msg.content
                if not reply:
                    reply = getattr(msg, 'reasoning_content', None)
                if reply:
                    return reply
                # Content is None — try next model
                continue
            except Exception as e:
                err = str(e)
                if "rate_limit" in err.lower() or "429" in err:
                    if attempt < len(models_to_try) - 1:
                        _time.sleep(3)
                        continue
                    return f"⚠️ {self.provider or 'LLM'} 配額暫時到限，稍後重試。"
                if "404" in err and attempt < len(models_to_try) - 1:
                    continue  # try fallback model
                import streamlit as st
                st.warning(f"[{self.provider}/{model}] {err[:200]}", icon="⚠️")
                from mcp_server.tools.signal import generate_signal
                return rule_based_response(question, generate_signal("BTCUSDT"))
        # All models failed
        from mcp_server.tools.signal import generate_signal
        return rule_based_response(question, generate_signal("BTCUSDT"))
