"""
CoinMetrics API - On-chain metrics (MVRV, Active Addresses)
https://docs.coinmetrics.io/api/v4
"""

import requests

# CoinMetrics free API
API_URL = "https://api.coinmetrics.io/v4/timeseries/asset-metrics"


def get_onchain_metrics(asset: str = "btc") -> dict:
    """
    Fetch on-chain metrics: MVRV, Active Addresses
    """
    try:
        params = {
            "assets": asset,
            "metrics": "mrv_lth_sopr%2Cactive_addresses",
            "limit": 1,
        }
        response = requests.get(API_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("data") and len(data["data"]) > 0:
            item = data["data"][0]
            return {
                "asset": asset,
                "mvrv": float(item.get("mrv_lth_sopr", 1.0)),
                "active_addresses": int(item.get("active_addresses", 0)),
                "success": True,
            }
    except Exception as e:
        pass

    # Mock data on failure
    return {
        "asset": asset,
        "mvrv": 1.2,
        "active_addresses": 800000,
        "success": False,
        "mock": True,
    }


def get_onchain_with_score(asset: str = "btc") -> dict:
    """
    Get on-chain metrics with scoring
    MVRV interpretation:
    - < 1.0: Undervalued (historically good buy zone) -> +2
    - 1.0-1.5: Slightly undervalued -> +1
    - 1.5-2.0: Fair value -> 0
    - 2.0-3.0: Slightly overvalued -> -1
    - > 3.0: Very overvalued -> -2
    """
    onchain = get_onchain_metrics(asset)
    mvrv = onchain.get("mvrv", 1.5)

    if mvrv < 1.0:
        score = 2
    elif mvrv < 1.5:
        score = 1
    elif mvrv < 2.0:
        score = 0
    elif mvrv < 3.0:
        score = -1
    else:
        score = -2

    onchain["score"] = score
    return onchain
