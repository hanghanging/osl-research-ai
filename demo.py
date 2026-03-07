#!/usr/bin/env python3
"""
OSL Research AI - CLI Demo
Market analysis via natural language input
"""

import sys
from mcp_server.tools.signal import generate_signal, get_signal_summary


def print_header():
    print("\n" + "=" * 60)
    print("📊 OSL Research AI — 市场分析")
    print("=" * 60)


def analyze_market(question: str = "BTC 现在该看多还是看空？") -> dict:
    """
    Main analysis function - takes natural language question
    Returns structured signal dict
    """
    print(f"\n问题: {question}")
    print("-" * 40)
    print("正在获取市场数据...\n")

    # Generate signal
    signal = generate_signal(symbol="BTCUSDT")

    return signal


def format_output(signal: dict):
    """Format and display the analysis results"""
    verdict = signal.get("verdict", "NEUTRAL")
    confidence = signal.get("confidence", 0.5)
    score = signal.get("score", "0/10")
    reasoning = signal.get("reasoning", "")

    # Direction mapping
    direction_map = {
        "BULLISH": ("短期看涨 / 中性偏多", "🟢"),
        "BEARISH": ("短期谨慎 / 中性偏空", "🔴"),
        "NEUTRAL": ("震荡整理 / 保持中性", "⚪"),
    }

    direction_text, emoji = direction_map.get(verdict, ("未知", "⚪"))

    # Print summary
    print(f"\n方向判断: {direction_text} (置信度: {confidence * 100:.0f}%)")
    print(f"综合评分: {score}")
    print("\n关键数据:")
    print(f"  {get_signal_summary(signal)}")
    print("\n逻辑链:")

    # Format reasoning with indentation
    for line in reasoning.split("\n"):
        print(f"  {line}")

    # Risk warning
    print("\n" + "⚠️ " + "风险提示: 本分析仅供参考，不构成投资建议。")
    print("    市场有风险，投资需谨慎。DYOR (Do Your Own Research)")

    return {
        "verdict": verdict,
        "direction": direction_text,
        "confidence": confidence,
        "score": score,
    }


def main():
    """Main CLI entry point"""
    print_header()

    # Default question or use command line arg
    question = "BTC 现在该看多还是看空？"
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])

    # Run analysis
    signal = analyze_market(question)

    # Display results
    result = format_output(signal)

    print("\n" + "=" * 60)
    print("✅ 分析完成")
    print("=" * 60)

    return result


if __name__ == "__main__":
    main()
