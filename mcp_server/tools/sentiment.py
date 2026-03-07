"""
Alternative.me Fear & Greed Index API
https://alternative.me/crypto/fear-and-greed-index/
"""

import requests

API_URL = "https://api.alternative.me/fng/"


def get_fear_greed() -> dict:
    """
    Fetch current Fear & Greed Index
    Returns: dict with value (0-100), classification, and timestamp
    """
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("data") and len(data["data"]) > 0:
            item = data["data"][0]
            return {
                "value": int(item.get("value", 50)),
                "value_classification": item.get("value_classification", "Neutral"),
                "timestamp": item.get("timestamp"),
                "success": True,
            }
    except Exception as e:
        pass

    # Mock data on failure
    return {
        "value": 50,
        "value_classification": "Neutral",
        "timestamp": None,
        "success": False,
        "mock": True,
    }


def get_fear_greed_with_score() -> dict:
    """
    Get Fear & Greed with scoring (-2 to +2)
    - Extreme Fear (0-25): +2 (contrarian bullish)
    - Fear (25-45): +1
    - Neutral (45-55): 0
    - Greed (55-75): -1
    - Extreme Greed (75-100): -2 (contrarian bearish)
    """
    fg = get_fear_greed()
    value = fg.get("value", 50)

    if value <= 25:
        score = 2
    elif value <= 45:
        score = 1
    elif value <= 55:
        score = 0
    elif value <= 75:
        score = -1
    else:
        score = -2

    fg["score"] = score
    return fg
