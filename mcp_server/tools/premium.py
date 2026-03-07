"""
Binance vs Coinbase Price Premium
"""

import requests

BINANCE_URL = "https://api.binance.com/api/v3/ticker/price"
COINBASE_URL = "https://api.coinbase.com/v2/prices/BTC-USD/spot"


def get_binance_price(symbol: str = "BTCUSDT") -> dict:
    """Get BTC price on Binance"""
    try:
        response = requests.get(BINANCE_URL, params={"symbol": symbol}, timeout=10)
        response.raise_for_status()
        data = response.json()
        return {
            "exchange": "binance",
            "price": float(data.get("price", 0)),
            "success": True,
        }
    except Exception as e:
        pass

    return {"exchange": "binance", "price": 50000, "success": False, "mock": True}


def get_coinbase_price(pair: str = "BTC-USD") -> dict:
    """Get BTC price on Coinbase"""
    try:
        response = requests.get(COINBASE_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        return {
            "exchange": "coinbase",
            "price": float(data.get("data", {}).get("amount", 0)),
            "success": True,
        }
    except Exception as e:
        pass

    return {"exchange": "coinbase", "price": 50000, "success": False, "mock": True}


def get_premium() -> dict:
    """
    Calculate premium: (Binance - Coinbase) / Coinbase * 100
    Positive premium = Binance higher (possible buying pressure)
    Negative premium = Coinbase higher (possible selling pressure)
    """
    binance = get_binance_price()
    coinbase = get_coinbase_price()

    if binance.get("success") and coinbase.get("success"):
        premium_pct = ((binance["price"] - coinbase["price"]) / coinbase["price"]) * 100
    else:
        premium_pct = 0.1  # Mock

    # Score: premium
    if premium_pct >= 0.5:
        score = -1  # High premium = bullish FOMO
    elif premium_pct <= -0.5:
        score = 1  # Negative premium = bearish
    else:
        score = 0

    return {
        "binance_price": binance.get("price"),
        "coinbase_price": coinbase.get("price"),
        "premium_pct": premium_pct,
        "score": score,
        "success": binance.get("success") and coinbase.get("success"),
    }
