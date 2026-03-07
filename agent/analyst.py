"""
OSL Analyst - Natural Language Q&A Layer
Provides intelligent responses to market questions using LLM or rule-based fallback
"""

import os
import json
from typing import Optional

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    import anthropic
except ImportError:
    anthropic = None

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


def get_market_signal_summary() -> dict:
    """Get real-time market signal data"""
    signal = generate_signal("BTCUSDT")
    return signal


def rule_based_response(question: str, signal: dict) -> str:
    """Generate natural language response using rule-based engine"""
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
    sentiment_label_cn, sentiment_insight = SENTIMENT_MAP.get(
        fg_class, ("中性", "市场情绪平稳")
    )

    derivs = data.get("derivatives", {})
    funding_rate = derivs.get("funding_rate", 0) * 100
    long_ratio = derivs.get("long_ratio", 0.5)

    if funding_rate > 0.01:
        deriv_insight = DERIVATIVES_INSIGHTS["high_funding"]
    elif funding_rate < -0.01:
        deriv_insight = DERIVATIVES_INSIGHTS["low_funding"]
    else:
        deriv_insight = DERIVATIVES_INSIGHTS["neutral"]

    if long_ratio > 0.6:
        deriv_insight += f" 多头仓位{long_ratio * 100:.0f}%过重。"
    elif long_ratio < 0.4:
        deriv_insight += f" 空头仓位{(1 - long_ratio) * 100:.0f}%较高。"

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

    reasoning_lines = [
        line.strip()
        for line in reasoning.split("\n")
        if line.strip() and "综合评分" not in line
    ][:3]
    reasoning_text = (
        "。".join(reasoning_lines) + "。" if reasoning_lines else "综合各维度数据分析。"
    )

    response = f"""根据当前市场数据分析：

【方向判断】
当前 BTC 市场综合评分 {score}，信号显示{verdict_cn}，置信度 {confidence_pct:.0f}%。

【数据支撑】
• 市场情绪：Fear & Greed 指数 {fg_value}（{sentiment_label_cn}）—— {sentiment_insight}
• 衍生品：资金费率 {funding_rate:.3f}% —— {deriv_insight}
• 链上：MVRV {mvrv:.2f} —— {onchain_insight}
• 期权结构：DVOL {dvol:.1f} —— {options_insight}

【逻辑链】
{reasoning_text}

⚠️ 以上分析仅供参考，不构成投资建议。"""

    return response


class OSLAnalyst:
    """
    OSL Research Analyst - Natural Language Q&A Interface

    Supports multiple LLM backends:
    1. OpenAI GPT (via OPENAI_API_KEY)
    2. Anthropic Claude (via ANTHROPIC_API_KEY)
    3. Rule-based fallback (no API key required)
    """

    def __init__(self):
        self.openai_key = os.environ.get("OPENAI_API_KEY")
        self.anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
        self.client = None
        self.llm_type = None

        if self.openai_key and OpenAI:
            self.client = OpenAI(api_key=self.openai_key)
            self.llm_type = "openai"
        elif self.anthropic_key and anthropic:
            self.client = anthropic.Anthropic(api_key=self.anthropic_key)
            self.llm_type = "anthropic"
        else:
            self.llm_type = "rule_based"

    def ask(self, question: str) -> str:
        """
        Process natural language question and return natural language answer

        Args:
            question: User's question in natural language

        Returns:
            Natural language answer
        """
        signal = get_market_signal_summary()

        if self.llm_type == "openai":
            return self._openai_response(question, signal)
        elif self.llm_type == "anthropic":
            return self._anthropic_response(question, signal)
        else:
            return rule_based_response(question, signal)

    def _build_prompt(self, question: str, signal: dict) -> str:
        """Build prompt with question and market data"""
        verdict = signal.get("verdict", "NEUTRAL")
        score = signal.get("score", "0/10")
        confidence = signal.get("confidence", 0.5)
        reasoning = signal.get("reasoning", "")

        data = signal.get("data", {})
        fg = data.get("fear_greed", {})
        derivs = data.get("derivatives", {})
        onchain = data.get("onchain", {})
        opts = data.get("options", {})

        prompt = f"""你是 OSL Research 的专业分析师。用户问题是："{question}"

当前市场数据：
- 综合评分：{score}
- 判断方向：{verdict}
- 置信度：{confidence * 100:.0f}%
- Fear & Greed：{fg.get("value", "N/A")} ({fg.get("value_classification", "Neutral")})
- 资金费率：{derivs.get("funding_rate", 0) * 100:.3f}%
- 多空比：{derivs.get("long_ratio", 0.5) * 100:.1f}% / {(1 - derivs.get("long_ratio", 0.5)) * 100:.1f}%
- MVRV：{onchain.get("mvrv", "N/A")}
- DVOL：{opts.get("dvol", "N/A")}

分析逻辑：
{reasoning}

请用专业的分析师语气，用中文回答用户的问题。回答要：
1. 直接回应用户的问题
2. 结合实时市场数据
3. 给出合理的分析逻辑
4. 适当提示风险

回答："""

        return prompt

    def _openai_response(self, question: str, signal: dict) -> str:
        """Get response from OpenAI"""
        prompt = self._build_prompt(question, signal)

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "你是 OSL Research 的专业加密货币分析师。",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=800,
            )
            return response.choices[0].message.content
        except Exception as e:
            return rule_based_response(question, signal)

    def _anthropic_response(self, question: str, signal: dict) -> str:
        """Get response from Anthropic Claude"""
        prompt = self._build_prompt(question, signal)

        try:
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=800,
                system="你是 OSL Research 的专业加密货币分析师。",
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text
        except Exception as e:
            return rule_based_response(question, signal)
