"""Load 1-minute BTCUSDT futures bars (Binance public data, no API key)."""
import json, time, urllib.request
import numpy as np
import pandas as pd

URL = "https://fapi.binance.com/fapi/v1/klines"

def download(days=30, symbol="BTCUSDT"):
    """Download the last `days` complete UTC days."""
    end = int(pd.Timestamp.now(tz="UTC").normalize().timestamp() * 1000)
    start = end - days * 86_400_000
    rows = []
    while start < end:
        url = f"{URL}?symbol={symbol}&interval=1m&startTime={start}&endTime={end - 1}&limit=1500"
        with urllib.request.urlopen(url, timeout=30) as r:
            batch = json.load(r)
        if not batch:
            break
        rows += batch
        start = batch[-1][0] + 60_000
        time.sleep(0.3)  # stay well within rate limits
    df = pd.DataFrame({
        "time": pd.to_datetime([r[0] for r in rows], unit="ms", utc=True),
        "close": [float(r[4]) for r in rows],
        "volume": [float(r[5]) for r in rows],        # BTC
        "quote_volume": [float(r[7]) for r in rows],  # USDT
    })
    return df

def synthetic(days=30, seed=1):
    """Fake data for offline testing. Never quote results from it."""
    rng = np.random.default_rng(seed)
    n = days * 1440
    minute = np.arange(n) % 1440
    shape = 1 + 0.6 * np.exp(-((minute - 840) / 180) ** 2)  # busier around 14:00 UTC
    volume = 120 * shape * rng.lognormal(0, 0.5, n)
    close = 60_000 * np.exp(np.cumsum(rng.normal(0, 0.0006, n)))
    return pd.DataFrame({
        "time": pd.date_range("2026-01-01", periods=n, freq="min", tz="UTC"),
        "close": close, "volume": volume, "quote_volume": close * volume,
    })
