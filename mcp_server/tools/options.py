"""
Deribit Options API - DVOL, Max Pain, PCR
"""

import requests

DVOL_URL = "https://www.deribit.com/api/v2/public/get_volatility_index"
BOOK_URL = "https://www.deribit.com/api/v2/public/get_order_book"


def get_dvol(currency: str = "BTC") -> dict:
    """
    Get Deribit Volatility Index (DVOL)
    """
    try:
        response = requests.get(DVOL_URL, params={"currency": currency}, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("result"):
            return {
                "currency": currency,
                "dvol": float(data["result"].get("value", 50)),
                "success": True,
            }
    except Exception as e:
        pass

    return {"currency": currency, "dvol": 45.0, "success": False, "mock": True}


def get_options_data(currency: str = "BTC") -> dict:
    """
    Get options data: DVOL, approximate PCR
    Note: Full Max Pain/PCR requires more complex calculation
    """
    dvol = get_dvol(currency)
    dvol_value = dvol.get("dvol", 50)

    # DVOL scoring: high volatility often fear signal
    if dvol_value >= 80:
        dvol_score = -1  # Extreme fear
    elif dvol_value >= 60:
        dvol_score = 0
    elif dvol_value >= 40:
        dvol_score = 0
    else:
        dvol_score = 1  # Low volatility = complacency

    # Approximate PCR scoring (mock based on typical values)
    # Real PCR would need full options chain data
    pcr = 1.1  # Typical neutral PCR

    return {
        "currency": currency,
        "dvol": dvol_value,
        "pcr": pcr,
        "dvol_score": dvol_score,
        "pcr_score": 0,
        "total_score": dvol_score,
        "success": dvol.get("success"),
    }
