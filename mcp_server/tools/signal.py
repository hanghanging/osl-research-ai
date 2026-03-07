"""
Signal Generator - Combines all market data for comprehensive analysis
"""

from .sentiment import get_fear_greed_with_score
from .derivatives import get_derivatives_data
from .options import get_options_data
from .onchain import get_onchain_with_score
from .premium import get_premium


def generate_signal(symbol: str = "BTCUSDT") -> dict:
    """
    Generate comprehensive market signal by combining all factors

    Scoring:
    - Each factor scores -2 to +2
    - Total score ranges from -10 to +10

    Verdict:
    - Score >= 4: BULLISH
    - Score <= -4: BEARISH
    - Otherwise: NEUTRAL

    Confidence: abs(score) / 10 (0.0 to 1.0)
    """
    # Fetch all data
    fg = get_fear_greed_with_score()
    derivs = get_derivatives_data(symbol)
    opts = get_options_data()
    onchain = get_onchain_with_score()
    prem = get_premium()

    # Extract scores
    fg_score = fg.get("score", 0)
    derivs_score = derivs.get("total_score", 0)
    opts_score = opts.get("total_score", 0)
    onchain_score = onchain.get("score", 0)
    prem_score = prem.get("score", 0)

    # Total score (cap at -10 to 10)
    total = fg_score + derivs_score + opts_score + onchain_score + prem_score
    total = max(-10, min(10, total))

    # Determine verdict
    if total >= 4:
        verdict = "BULLISH"
    elif total <= -4:
        verdict = "BEARISH"
    else:
        verdict = "NEUTRAL"

    # Confidence (0.0 to 1.0)
    confidence = abs(total) / 10

    # Score display
    score_display = f"+{total}/10" if total >= 0 else f"{total}/10"

    # Build detailed reasoning
    reasoning_parts = []

    # Fear & Greed
    fg_val = fg.get("value", 50)
    fg_class = fg.get("value_classification", "Neutral")
    reasoning_parts.append(
        f"Fear&Greed Index: {fg_val} ({fg_class}), score: {fg_score:+d}. "
        f"{'极端恐慌是逆向买入信号' if fg_val <= 25 else '恐慌情绪利于多头' if fg_val < 45 else '中性区域' if fg_val <= 55 else '贪婪利于空头' if fg_val < 75 else '极端贪婪预警回调风险'}."
    )

    # Derivatives
    funding = derivs.get("funding_rate", 0)
    ls_ratio = derivs.get("long_ratio", 0.5)
    derivs_score_val = derivs.get("total_score", 0)
    reasoning_parts.append(
        f"合约市场: 资金费率 {funding * 100:.3f}%, 多空比 {ls_ratio * 100:.1f}/{100 - ls_ratio * 100:.1f}, score: {derivs_score_val:+d}. "
        f"{'高资金费率市场过热' if funding >= 0.001 else '负费率暗示过度看空' if funding <= -0.001 else '资金费率中性'}. "
        f"{'多头过重风险累积' if ls_ratio >= 0.6 else '空头过重或有反弹机会' if ls_ratio <= 0.4 else '多空平衡'}."
    )

    # Options
    dvol = opts.get("dvol", 50)
    opts_score_val = opts.get("total_score", 0)
    reasoning_parts.append(
        f"期权市场: DVOL {dvol:.1f}, score: {opts_score_val:+d}. "
        f"{'高波动率伴随恐慌' if dvol >= 60 else '低波动率市场过于自满' if dvol < 40 else '波动率中性'}."
    )

    # On-chain
    mvrv = onchain.get("mvrv", 1.5)
    onchain_score_val = onchain.get("score", 0)
    reasoning_parts.append(
        f"链上数据: MVRV {mvrv:.2f}, score: {onchain_score_val:+d}. "
        f"{'长期持有者盈利面较好' if mvrv > 1.5 else '长期持有者接近成本' if mvrv > 1.0 else '长期套牢区域或现机会'}. "
        f"MVRV{'低于1.0是历史性买入机会' if mvrv < 1.0 else '在合理区间' if mvrv < 2.0 else '已偏高'}."
    )

    # Premium
    premium = prem.get("premium_pct", 0)
    prem_score_val = prem.get("score", 0)
    reasoning_parts.append(
        f"交易所溢价: Binance相对Coinbase {premium:+.2f}%, score: {prem_score_val:+d}. "
        f"{'正向溢价显示买入热情' if premium >= 0.5 else '负溢价显示抛售压力' if premium <= -0.5 else '两交易所价格接近，市场相对平衡'}."
    )

    # Combined analysis
    reasoning_parts.append(
        f"\n综合评分: {total:+d}/10, 判断: {verdict}. "
        f"各因子贡献: 情绪{fg_score:+d} + 合约{derivs_score_val:+d} + 期权{opts_score_val:+d} + 链上{onchain_score_val:+d} + 溢价{prem_score_val:+d}."
    )

    reasoning = "\n".join(reasoning_parts)

    return {
        "verdict": verdict,
        "confidence": confidence,
        "score": score_display,
        "score_raw": total,
        "reasoning": reasoning,
        "data": {
            "fear_greed": fg,
            "derivatives": derivs,
            "options": opts,
            "onchain": onchain,
            "premium": prem,
        },
    }


def get_signal_summary(signal: dict) -> str:
    """Format signal as readable summary"""
    data = signal.get("data", {})

    fg = data.get("fear_greed", {})
    derivs = data.get("derivatives", {})
    onchain = data.get("onchain", {})

    key_data = f"Fear&Greed {fg.get('value', 'N/A')} / Funding {derivs.get('funding_rate', 0) * 100:.2f}% / MVRV {onchain.get('mvrv', 'N/A')}"

    return key_data
