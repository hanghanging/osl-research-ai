"""
OSL Research AI — Full Market Data Layer
Ported from BTC Daily Alert v3.0 — all 20+ factors
"""

import urllib.request, json, sys, statistics
from datetime import datetime, timezone, timedelta
from collections import defaultdict
import concurrent.futures

H = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)',
    'Accept': 'application/json'
}

def fetch(url, timeout=12):
    req = urllib.request.Request(url, headers=H)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def safe(fn):
    try: return fn()
    except Exception as e:
        return None

# ── CRYPTO FETCHERS ──────────────────────────────────────────────────────────

def get_prices():
    try:
        cb = float(fetch("https://api.coinbase.com/v2/prices/BTC-USD/spot", timeout=8)['data']['amount'])
    except:
        cb = None
    try:
        cg = float(fetch("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd", timeout=8)["bitcoin"]["usd"])
    except:
        cg = None
    price = cb or cg or 0
    # Use Bybit as global reference (Binance is blocked on Streamlit Cloud AWS IPs — skip it)
    ref_price = None
    try:
        ref_price = float(fetch("https://api.bybit.com/v5/market/tickers?category=spot&symbol=BTCUSDT", timeout=8)['result']['list'][0]['lastPrice'])
    except:
        pass
    if not ref_price:
        ref_price = cg or price  # last resort fallback
    prem = (cb - ref_price) if cb and ref_price else 0
    return {"coinbase": cb or price, "binance": ref_price, "coingecko": cg, "price": price,
            "premium": prem, "premium_pct": prem / ref_price * 100 if ref_price else 0}

def get_fear_greed():
    d = fetch("https://api.alternative.me/fng/?limit=7")
    rows = d['data']
    history = [{"date": datetime.fromtimestamp(int(r['timestamp']), tz=timezone.utc).strftime('%m-%d'),
                "value": int(r['value']), "label": r['value_classification']} for r in rows]
    return {"current": int(rows[0]['value']), "label": rows[0]['value_classification'], "history": history}

def get_funding_rate():
    # Binance fapi is blocked on Streamlit Cloud (AWS IPs) — go straight to Bybit
    # Bybit fallback
    try:
        d = fetch("https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&limit=5")
        rows = d['result']['list']
        history = [{"time": datetime.fromtimestamp(int(r['fundingRateTimestamp']) / 1000, tz=timezone.utc).strftime('%m-%d %H:%M'),
                    "rate": float(r['fundingRate']) * 100} for r in rows]
        history.reverse()
        # Get current (next) funding rate from Bybit ticker
        try:
            ticker = fetch("https://api.bybit.com/v5/market/tickers?category=linear&symbol=BTCUSDT")
            current_rate = float(ticker['result']['list'][0].get('fundingRate', history[-1]['rate'] if history else 0)) * 100
        except:
            current_rate = history[-1]['rate'] if history else 0
        return {"current": current_rate, "history": history, "source": "bybit"}
    except:
        pass
    # OKX fallback
    try:
        d = fetch("https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP")
        rate = float(d['data'][0]['fundingRate']) * 100
        return {"current": rate, "history": [], "source": "okx"}
    except:
        return {"current": 0, "history": [], "source": "none"}

def get_open_interest():
    # Binance fapi blocked on Streamlit Cloud — use Bybit directly
    # Bybit fallback
    try:
        snap = fetch("https://api.bybit.com/v5/market/open-interest?category=linear&symbol=BTCUSDT&intervalTime=1h&limit=1")
        current = float(snap['result']['list'][0]['openInterest']) if snap['result']['list'] else 0
        hist_d = fetch("https://api.bybit.com/v5/market/open-interest?category=linear&symbol=BTCUSDT&intervalTime=1d&limit=7")
        history = [{"date": datetime.fromtimestamp(int(r['timestamp']) / 1000, tz=timezone.utc).strftime('%m-%d'),
                    "oi_btc": float(r['openInterest']), "oi_usd": 0} for r in hist_d['result']['list']]
        history.reverse()
        return {"current_btc": current, "history": history}
    except:
        return {"current_btc": 0, "history": []}

def get_ls_ratio():
    # Binance fapi blocked on Streamlit Cloud — use Bybit directly
    try:
        d = fetch("https://api.bybit.com/v5/market/account-ratio?category=linear&symbol=BTCUSDT&period=1h&limit=1")
        row = d['result']['list'][0]
        buy = float(row['buyRatio'])
        sell = float(row['sellRatio'])
        return {"long_ratio": buy, "short_ratio": sell}
    except:
        return {"long_ratio": 0.5, "short_ratio": 0.5}

def get_dvol():
    end_ts = int(datetime.now(timezone.utc).timestamp() * 1000)
    start_hist = end_ts - 30 * 86400 * 1000
    rows_hist = fetch(f"https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=BTC&start_timestamp={start_hist}&end_timestamp={end_ts}&resolution=86400")['result']['data']
    closes = [r[4] for r in rows_hist]
    return {
        "current": closes[-1] if closes else 50,
        "avg30": statistics.mean(closes) if closes else 50,
        "high30": max(closes) if closes else 50,
        "low30": min(closes) if closes else 50,
        "history": [{"date": datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc).strftime('%m-%d'), "close": r[4]} for r in rows_hist[-10:]]
    }

def get_mvrv():
    rows = fetch("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=CapMVRVCur&frequency=1d&page_size=7")['data']
    history = [{"date": r['time'][:10], "mvrv": float(r['CapMVRVCur'])} for r in rows if r.get('CapMVRVCur')]
    return {"current": history[-1]['mvrv'] if history else 1.5, "history": history}

def get_onchain():
    results = {}
    for metric, key in [("AdrActCnt", "active_addr"), ("HashRate", "hash_rate")]:
        try:
            rows = fetch(f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics={metric}&frequency=1d&page_size=7")['data']
            history = [{"date": r['time'][:10], "value": float(r.get(metric, 0) or 0)} for r in rows if r.get(metric)]
            results[key] = {"current": history[-1]['value'] if history else None, "history": history}
        except:
            results[key] = {"current": None, "history": []}
    return results

# ── MACRO FETCHERS ───────────────────────────────────────────────────────────

def get_macro():
    results = {}
    tickers = {'dxy': 'DX-Y.NYB', 'tnx': '%5ETNX', 'vix': '%5EVIX',
               'spx': '%5EGSPC', 'gold': 'GC%3DF', 'nq': '%5EIXIC'}
    for key, ticker in tickers.items():
        try:
            raw = fetch(f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=15d")
            closes_raw = raw['chart']['result'][0]['indicators']['quote'][0]['close']
            timestamps_raw = raw['chart']['result'][0]['timestamp']
            pairs = [(ts, c) for ts, c in zip(timestamps_raw, closes_raw) if c]
            if pairs:
                results[key] = {
                    'current': pairs[-1][1],
                    'prev': pairs[-2][1] if len(pairs) > 1 else pairs[-1][1],
                    'week_ago': pairs[-5][1] if len(pairs) >= 5 else pairs[0][1],
                }
        except:
            results[key] = None
    try:
        req2y = urllib.request.Request("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2", headers=H)
        with urllib.request.urlopen(req2y, timeout=12) as r2y:
            raw2y = [l.split(',') for l in r2y.read().decode('utf-8').strip().split('\n')[1:]]
        rows2y = [{'date': r[0], 'v': float(r[1])} for r in raw2y if len(r) == 2 and r[1].strip() not in ('.', '')]
        rows2y = rows2y[-15:]
        if rows2y:
            results['tsy2y'] = {
                'current': rows2y[-1]['v'],
                'prev': rows2y[-2]['v'] if len(rows2y) > 1 else rows2y[-1]['v'],
                'week_ago': rows2y[-6]['v'] if len(rows2y) >= 6 else rows2y[0]['v'],
            }
    except:
        pass
    return results

def get_btc_nasdaq_corr():
    btc_raw = fetch("https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=35&interval=daily")
    btc_prices = [p[1] for p in btc_raw['prices']][-31:]
    nq_raw = fetch("https://query1.finance.yahoo.com/v8/finance/chart/%5EIXIC?interval=1d&range=35d")
    nq_closes = [c for c in nq_raw['chart']['result'][0]['indicators']['quote'][0]['close'] if c][-31:]
    n = min(len(btc_prices), len(nq_closes))
    btc_r = [btc_prices[i + 1] / btc_prices[i] - 1 for i in range(n - 1)]
    nq_r = [nq_closes[i + 1] / nq_closes[i] - 1 for i in range(n - 1)]
    n2 = min(len(btc_r), len(nq_r))
    btc_r, nq_r = btc_r[:n2], nq_r[:n2]
    mean_b, mean_n = statistics.mean(btc_r), statistics.mean(nq_r)
    cov = sum((b - mean_b) * (nn - mean_n) for b, nn in zip(btc_r, nq_r)) / n2
    return round(cov / (statistics.stdev(btc_r) * statistics.stdev(nq_r)), 3)

def get_stablecoin_supply():
    d = fetch("https://stablecoins.llama.fi/stablecoins?includePrices=true")
    pegged = [s for s in d['peggedAssets'] if s.get('pegType') == 'peggedUSD']
    now = sum(float(s.get('circulating', {}).get('peggedUSD', 0) or 0) for s in pegged)
    week = sum(float(s.get('circulatingPrevWeek', {}).get('peggedUSD', 0) or 0) for s in pegged)
    month = sum(float(s.get('circulatingPrevMonth', {}).get('peggedUSD', 0) or 0) for s in pegged)
    return {'total': now,
            'w_chg_pct': (now - week) / week * 100 if week > 0 else 0,
            'm_chg_pct': (now - month) / month * 100 if month > 0 else 0}

# ── SIGNAL ENGINE ────────────────────────────────────────────────────────────

def score_factor(name, value):
    if name == "fear_greed":
        if value <= 20:  return "🔴", f"极度恐慌 {value} — 历史逆向区"
        if value <= 35:  return "🟡", f"恐惧 {value}"
        if value <= 65:  return "🟢", f"中性 {value}"
        if value <= 80:  return "🟡", f"贪婪 {value} — 注意"
        return "🔴", f"极度贪婪 {value} — 顶部警示"
    if name == "funding_rate":
        if value < -0.05: return "🟢", f"极负资金费 {value:+.4f}% — 逆向信号"
        if value < 0:     return "🟢", f"资金费负值 {value:+.4f}%"
        if value < 0.01:  return "🟢", f"资金费中性 {value:+.4f}%"
        if value < 0.05:  return "🟠", f"资金费偏高 {value:+.4f}%"
        return "🔴", f"资金费过热 {value:+.4f}% — 多头拥挤"
    if name == "oi_change":
        if value > 15:   return "🟡", f"OI激增 {value:+.1f}% — 杠杆预警"
        if value > 5:    return "🟠", f"OI增加 {value:+.1f}%"
        if value < -10:  return "🟢", f"OI去杠杆 {value:+.1f}%"
        return "🟢", f"OI正常 {value:+.1f}%"
    if name == "mvrv":
        if value > 3.7:  return "🔴", f"MVRV {value:.2f}x — 历史顶部"
        if value > 2.5:  return "🟡", f"MVRV {value:.2f}x — 牛市中段"
        if value > 1.0:  return "🟢", f"MVRV {value:.2f}x — 积累区"
        return "🟣", f"MVRV {value:.2f}x — 历史底部"
    if name == "dvol":
        if value > 85:   return "🔴", f"DVOL {value:.1f} — 极端波动"
        if value > 70:   return "🟡", f"DVOL {value:.1f} — 高波动"
        if value > 50:   return "🟠", f"DVOL {value:.1f} — 中性偏高"
        if value > 35:   return "🟢", f"DVOL {value:.1f} — 正常"
        return "🔵", f"DVOL {value:.1f} — 低波动"
    if name == "cb_premium":
        if value > 0.15:  return "🟢", f"Coinbase溢价 {value:+.3f}% — 美国端强买"
        if value > 0.05:  return "🟢", f"Coinbase溢价 {value:+.3f}% — 偏多"
        if value > -0.05: return "🟠", f"Coinbase溢价 {value:+.3f}% — 中性"
        if value > -0.2:  return "🟡", f"Coinbase溢价 {value:+.3f}% — 偏弱"
        return "🔴", f"Coinbase溢价 {value:+.3f}% — 美国端抛压"
    return "⚪", str(value)

def score_macro(macro, corr):
    signals = {}
    if not macro:
        return signals
    if macro.get('dxy'):
        dxy = macro['dxy']['current']
        w = macro['dxy']['week_ago']
        chg = (dxy - w) / w * 100
        if chg > 1.5:    signals['dxy'] = ("🔴", f"DXY {dxy:.2f} ({chg:+.2f}%/周) — 美元急涨，BTC承压")
        elif chg > 0.5:  signals['dxy'] = ("🟡", f"DXY {dxy:.2f} ({chg:+.2f}%/周) — 美元温和走强")
        elif chg > -0.5: signals['dxy'] = ("🟢", f"DXY {dxy:.2f} ({chg:+.2f}%/周) — 美元平稳")
        else:             signals['dxy'] = ("🟢", f"DXY {dxy:.2f} ({chg:+.2f}%/周) — 美元走弱，BTC受益")
    if macro.get('vix'):
        vix = macro['vix']['current']
        if vix > 30:    signals['vix'] = ("🔴", f"VIX {vix:.1f} — 极端恐惧")
        elif vix > 25:  signals['vix'] = ("🟡", f"VIX {vix:.1f} — 市场恐惧")
        elif vix > 20:  signals['vix'] = ("🟠", f"VIX {vix:.1f} — 轻度不安")
        else:            signals['vix'] = ("🟢", f"VIX {vix:.1f} — 市场平稳")
    if macro.get('tnx'):
        tnx = macro['tnx']['current']
        w = macro['tnx']['week_ago']
        chg = tnx - w
        if chg > 0.15:   signals['tnx'] = ("🔴", f"10Y {tnx:.3f}% ({chg:+.3f}%/周) — 利率急升")
        elif chg > 0.05: signals['tnx'] = ("🟡", f"10Y {tnx:.3f}% ({chg:+.3f}%/周) — 利率上行")
        elif chg > -0.05:signals['tnx'] = ("🟢", f"10Y {tnx:.3f}% ({chg:+.3f}%/周) — 利率平稳")
        else:             signals['tnx'] = ("🟢", f"10Y {tnx:.3f}% ({chg:+.3f}%/周) — 利率下行")
    if macro.get('tsy2y'):
        y2 = macro['tsy2y']['current']
        w = macro['tsy2y']['week_ago']
        chg = y2 - w
        signals['tsy2y'] = ("🔴" if chg > 0.15 else "🟡" if chg > 0.05 else "🟢",
                            f"2Y {y2:.3f}% ({chg:+.3f}%/周)")
    if macro.get('tnx') and macro.get('tsy2y'):
        spread = macro['tnx']['current'] - macro['tsy2y']['current']
        if spread < -0.5:   signals['yc_spread'] = ("🔴", f"收益率曲线倒挂 {spread:+.2f}% — 衰退信号")
        elif spread < 0:    signals['yc_spread'] = ("🟡", f"收益率曲线倒挂 {spread:+.2f}%")
        elif spread < 1.5:  signals['yc_spread'] = ("🟢", f"收益率曲线正常 {spread:+.2f}%")
        else:                signals['yc_spread'] = ("🟢", f"收益率曲线陡峭 {spread:+.2f}%")
    if corr is not None:
        if corr > 0.7:   signals['btc_nq_corr'] = ("🟡", f"BTC-NQ相关性 {corr:.2f} — 宏观主导")
        elif corr > 0.4: signals['btc_nq_corr'] = ("🟠", f"BTC-NQ相关性 {corr:.2f} — 中等相关")
        else:             signals['btc_nq_corr'] = ("🟢", f"BTC-NQ相关性 {corr:.2f} — 解耦，链上因子主导")
    return signals

def composite_signal(signals):
    score = sum({'🔴': -2, '🟡': -1, '🟠': 0, '🟢': 1, '🟣': 2, '🔵': 1, '⚪': 0}.get(e, 0)
                for e, _ in signals.values())
    total = max(len(signals), 1)
    pct = score / (total * 2) * 100
    if pct >= 40:   return "BULLISH", f"综合偏多 (得分 {score:+d}/{total * 2})"
    if pct >= 10:   return "MILD_BULL", f"轻度偏多 (得分 {score:+d}/{total * 2})"
    if pct >= -10:  return "NEUTRAL", f"中性 (得分 {score:+d}/{total * 2})"
    if pct >= -40:  return "MILD_BEAR", f"轻度偏空 (得分 {score:+d}/{total * 2})"
    return "BEARISH", f"综合偏空 (得分 {score:+d}/{total * 2})"

# ── MAIN ENTRY ───────────────────────────────────────────────────────────────

def get_full_market_data() -> dict:
    """
    Fetch all 20+ market factors in parallel.
    Returns structured dict for LLM context and UI display.
    """
    fetchers = {
        "prices": get_prices,
        "fear_greed": get_fear_greed,
        "funding": get_funding_rate,
        "oi": get_open_interest,
        "ls_ratio": get_ls_ratio,
        "dvol": get_dvol,
        "mvrv": get_mvrv,
        "onchain": get_onchain,
        "macro": get_macro,
        "corr": get_btc_nasdaq_corr,
        "stablecoin": get_stablecoin_supply,
        # Extended free sources
        "fed": get_fed_data,
        "btc_dom": get_btc_dominance,
        "etf": get_etf_flows,
        "news": get_news_sentiment,
        "nvt": get_nvt,
        "oil": get_oil,
    }

    raw = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(v): k for k, v in fetchers.items()}
        for future in concurrent.futures.as_completed(futures, timeout=25):
            key = futures[future]
            try:
                raw[key] = future.result()
            except Exception:
                raw[key] = None

    # Ensure all keys exist
    for k in fetchers:
        if k not in raw:
            raw[k] = None

    btc_price = 0
    if raw.get("prices"):
        btc_price = raw["prices"].get("price") or raw["prices"].get("coinbase") or 0

    # Build signals
    signals = {}
    if raw.get("prices") and raw["prices"].get("premium_pct") is not None:
        signals["cb_premium"] = score_factor("cb_premium", raw["prices"]["premium_pct"])
    if raw.get("fear_greed") and raw["fear_greed"].get("current") is not None:
        signals["fear_greed"] = score_factor("fear_greed", raw["fear_greed"]["current"])
    if raw.get("funding") and raw["funding"].get("current") is not None:
        signals["funding"] = score_factor("funding_rate", raw["funding"]["current"])
    if raw.get("oi") and raw["oi"].get("history") and len(raw["oi"]["history"]) >= 2:
        h = raw["oi"]["history"]
        chg = (h[-1]["oi_btc"] - h[-2]["oi_btc"]) / h[-2]["oi_btc"] * 100 if h[-2]["oi_btc"] else 0
        signals["oi"] = score_factor("oi_change", chg)
    if raw.get("dvol") and raw["dvol"].get("current"):
        signals["dvol"] = score_factor("dvol", raw["dvol"]["current"])
    if raw.get("mvrv") and raw["mvrv"].get("current"):
        signals["mvrv"] = score_factor("mvrv", raw["mvrv"]["current"])

    macro_sigs = score_macro(raw.get("macro"), raw.get("corr"))
    signals.update(macro_sigs)

    composite, composite_note = composite_signal(signals)

    from datetime import datetime, timezone as _tz
    return {
        "raw": raw,
        "signals": signals,
        "composite": composite,
        "composite_note": composite_note,
        "btc_price": btc_price,
        "fetched_at": datetime.now(_tz.utc).strftime("%H:%M:%S UTC"),
        "fetched_ts": __import__("time").time(),
    }

# ── EXTENDED FREE DATA SOURCES ───────────────────────────────────────────────

def get_fed_data():
    """Fed Funds Rate proxy via ^IRX (13-week T-bill, fast, Yahoo Finance)
    + 3-month SOFR as effective rate proxy"""
    result = {}
    # 13-week T-bill yield ≈ effective Fed Funds Rate
    try:
        raw = fetch("https://query1.finance.yahoo.com/v8/finance/chart/%5EIRX?interval=1d&range=5d", timeout=8)
        closes = [c for c in raw['chart']['result'][0]['indicators']['quote'][0].get('close',[]) if c]
        if closes:
            result['fed_rate'] = {'current': closes[-1], 'prev': closes[-2] if len(closes)>1 else closes[-1]}
    except:
        result['fed_rate'] = None
    # US 5Y yield as M2 proxy (correlated with money supply expansion)
    try:
        raw = fetch("https://query1.finance.yahoo.com/v8/finance/chart/%5EFVX?interval=1d&range=5d", timeout=8)
        closes = [c for c in raw['chart']['result'][0]['indicators']['quote'][0].get('close',[]) if c]
        if closes:
            result['ust5y'] = {'current': closes[-1]}
    except:
        result['ust5y'] = None
    return result

def get_btc_dominance():
    """BTC dominance from CoinGecko global market data"""
    try:
        d = fetch("https://api.coingecko.com/api/v3/global", timeout=8)
        dom = d['data']['market_cap_percentage']['btc']
        return {'btc_dom': round(dom, 2)}
    except:
        return None

def get_etf_flows():
    """Spot BTC ETF activity proxy via Yahoo Finance (IBIT, FBTC, GBTC volumes)"""
    result = {}
    tickers = {'IBIT': 'BlackRock', 'FBTC': 'Fidelity', 'GBTC': 'Grayscale'}
    for ticker, name in tickers.items():
        try:
            raw = fetch(f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=5d", timeout=8)
            q = raw['chart']['result'][0]['indicators']['quote'][0]
            closes = [c for c in q.get('close',[]) if c]
            volumes = [v for v in q.get('volume',[]) if v]
            if closes and volumes:
                result[ticker] = {
                    'name': name,
                    'price': closes[-1],
                    'volume': volumes[-1],
                    'vol_5d_avg': statistics.mean(volumes[-5:]) if len(volumes) >= 5 else volumes[-1],
                    'vol_vs_avg': volumes[-1] / statistics.mean(volumes[-5:]) if len(volumes) >= 5 and statistics.mean(volumes[-5:]) else 1.0
                }
        except:
            result[ticker] = None
    return result if any(result.values()) else None

def get_news_sentiment():
    """Latest crypto headlines from multiple RSS sources"""
    import xml.etree.ElementTree as ET
    sources = [
        "https://www.coindesk.com/arc/outboundfeeds/rss/?outputType=xml",
        "https://cointelegraph.com/rss",
        "https://decrypt.co/feed",
    ]
    headlines = []
    for url in sources:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': '*/*'})
            with urllib.request.urlopen(req, timeout=8) as r:
                xml_data = r.read().decode('utf-8', errors='ignore')
            root = ET.fromstring(xml_data)
            items = root.findall('.//item')[:5]
            for item in items:
                title = item.findtext('title', '').strip()
                if title and len(title) > 10:
                    headlines.append({'title': title, 'source': url.split('/')[2]})
            if headlines:
                break  # got enough from first working source
        except:
            continue
    return {'headlines': headlines[:6], 'count': len(headlines)} if headlines else None

def get_nvt():
    """NVT Ratio + exchange netflow from CoinMetrics community"""
    result = {}
    for metric, key in [("NVTAdj", "nvt"), ("FlowOutExNtv", "exchange_outflow")]:
        try:
            rows = fetch(f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics={metric}&frequency=1d&page_size=7")['data']
            vals = [{'date': r['time'][:10], 'value': float(r.get(metric, 0) or 0)} for r in rows if r.get(metric)]
            if vals:
                result[key] = {'current': vals[-1]['value'], 'history': vals}
        except:
            result[key] = None
    return result if result else None

def get_oil():
    """Crude oil price (WTI) from Yahoo Finance"""
    try:
        raw = fetch("https://query1.finance.yahoo.com/v8/finance/chart/CL%3DF?interval=1d&range=5d", timeout=8)
        closes = [c for c in raw['chart']['result'][0]['indicators']['quote'][0].get('close',[]) if c]
        if closes:
            return {'current': closes[-1], 'prev': closes[-2] if len(closes)>1 else closes[-1]}
    except:
        return None
