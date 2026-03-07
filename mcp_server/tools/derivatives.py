"""
Binance Futures API - Funding Rate, Open Interest, Long/Short Ratio
"""

import requests

FUNDING_URL = "https://fapi.binance.com/fapi/v1/premiumIndex"
OI_URL = "https://fapi.binance.com/fapi/v1/openInterest"
LS_RATIO_URL = "https://fapi.binance.com/futures/data/globalLongShortRatio"


def get_funding_rate(symbol: str = "BTCUSDT") -> dict:
    """
    Fetch current funding rate for given symbol
    """
    try:
        response = requests.get(FUNDING_URL, params={"symbol": symbol}, timeout=10)
        response.raise_for_status()
        data = response.json()

        return {
            "symbol": symbol,
            "funding_rate": float(data.get("lastFundingRate", 0)),
            "next_funding_time": data.get("nextFundingTime"),
            "success": True,
        }
    except Exception as e:
        pass

    return {
        "symbol": symbol,
        "funding_rate": 0.0001,
        "next_funding_time": None,
        "success": False,
        "mock": True,
    }


def get_open_interest(symbol: str = "BTCUSDT") -> dict:
    """
    Fetch open interest for given symbol
    """
    try:
        response = requests.get(OI_URL, params={"symbol": symbol}, timeout=10)
        response.raise_for_status()
        data = response.json()

        return {
            "symbol": symbol,
            "open_interest": float(data.get("openInterest", 0)),
            "success": True,
        }
    except Exception as e:
        pass

    return {
        "symbol": symbol,
        "open_interest": 500000000,
        "success": False,
        "mock": True,
    }


def get_long_short_ratio(symbol: str = "BTCUSDT") -> dict:
    """
    Fetch long/short ratio for given symbol
    """
    try:
        response = requests.get(
            LS_RATIO_URL,
            params={"symbol": symbol, "periodType": "15m", "limit": 1},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        if data and len(data) > 0:
            item = data[0]
            return {
                "symbol": symbol,
                "long_account": float(item.get("longAccount", 0.5)),
                "short_account": float(item.get("shortAccount", 0.5)),
                "success": True,
            }
    except Exception as e:
        pass

    return {
        "symbol": symbol,
        "long_account": 0.5,
        "short_account": 0.5,
        "success": False,
        "mock": True,
    }


def get_derivatives_data(symbol: str = "BTCUSDT") -> dict:
    """
    Get all derivatives data combined
    """
    funding = get_funding_rate(symbol)
    oi = get_open_interest(symbol)
    ls = get_long_short_ratio(symbol)

    funding_rate = funding.get("funding_rate", 0)
    long_ratio = ls.get("long_account", 0.5)

    # Score: funding rate
    if funding_rate >= 0.001:
        funding_score = -1  # High funding = market too bullish, slightly bearish
    elif funding_rate <= -0.001:
        funding_score = 1  # Negative funding = market too bearish, slightly bullish
    else:
        funding_score = 0

    # Score: long/short ratio
    if long_ratio >= 0.6:
        ls_score = -2  # Very long heavy
    elif long_ratio >= 0.55:
        ls_score = -1
    elif long_ratio <= 0.4:
        ls_score = 2  # Very short heavy
    elif long_ratio <= 0.45:
        ls_score = 1
    else:
        ls_score = 0

    return {
        "symbol": symbol,
        "funding_rate": funding_rate,
        "funding_score": funding_score,
        "open_interest": oi.get("open_interest"),
        "long_ratio": long_ratio,
        "ls_score": ls_score,
        "total_score": funding_score + ls_score,
        "success": funding.get("success") and oi.get("success") and ls.get("success"),
    }
