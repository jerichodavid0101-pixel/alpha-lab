"""Massive (Polygon) day bars (raw + adjusted) and 1-minute bars for IWM/SPY 2017+ (plan limit).
Stores regular-session minutes only (09:30-15:59 ET) plus pre-open 04:00-09:29 summary not kept."""
import os, sys, time, hashlib, json
from pathlib import Path
import pandas as pd, requests
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
K = os.environ["MASSIVE_API_KEY"]
def aggs(t, a, b, span, adjusted):
    url = f"https://api.massive.com/v2/aggs/ticker/{t}/range/1/{span}/{a}/{b}"
    p = {"adjusted": str(adjusted).lower(), "sort": "asc", "limit": 50000, "apiKey": K}; rows = []
    while url:
        for i in range(5):
            r = requests.get(url, params=p, timeout=60)
            if r.status_code == 200: break
            time.sleep(3 * (i + 1))
        else: raise RuntimeError(f"{r.status_code} {r.text[:200]}")
        j = r.json(); rows += j.get("results", []); url = j.get("next_url"); p = {"apiKey": K}
    df = pd.DataFrame(rows)
    if df.empty: return df
    df["ts"] = pd.to_datetime(df["t"], unit="ms", utc=True).dt.tz_convert("America/New_York")
    return df.set_index("ts").rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume", "vw": "vwap", "n": "trades"}).drop(columns="t")
which = sys.argv[1]
tick = sys.argv[2:] or ["IWM", "SPY"]
for t in tick:
    if which == "day":
        for adj in [False, True]:
            df = aggs(t, "2015-01-01", "2026-12-16", "day", adj); df.index = (df.index.tz_convert("UTC") + pd.Timedelta(hours=12)).tz_localize(None).normalize()  # Massive day-bar ts is midnight ET or 23:00 ET prior day depending on DST; +12h UTC is robust
            df.to_parquet(RAW / f"massive_day_{t}_{'adj' if adj else 'raw'}.parquet"); print(t, adj, len(df), df.index.min(), df.index.max())
    else:
        out = []
        for y in range(2016, 2027):
            try:
                df = aggs(t, f"{y}-01-01", f"{y}-12-31", "minute", True)
            except Exception as e:
                print(t, y, "FAIL", e); continue
            if df.empty: print(t, y, "empty"); continue
            df = df.between_time("09:30", "15:59"); out.append(df); print(t, y, len(df), flush=True)
        pd.concat(out).to_parquet(RAW / f"massive_min_{t}.parquet")
