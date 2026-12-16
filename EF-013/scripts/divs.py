"""Dividends/splits from Massive reference API (Yahoo rate-limited this call)."""
import os, requests, pandas as pd
from pathlib import Path
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"; K = os.environ["MASSIVE_API_KEY"]
def ref(path, t):
    url = f"https://api.massive.com/v3/reference/{path}"; p = {"ticker": t, "limit": 1000, "apiKey": K}; out = []
    while url:
        j = requests.get(url, params=p, timeout=60).json(); out += j.get("results", []); url = j.get("next_url"); p = {"apiKey": K}
    return pd.DataFrame(out)
for t in ["IWM", "SPY", "IJR", "VTWO", "VB", "SCHA", "MDY"]:
    d = ref("dividends", t); s = ref("splits", t)
    d.to_parquet(RAW / f"massive_div_{t}.parquet")
    print(t, len(d), "divs", d["ex_dividend_date"].min() if len(d) else None, "-", d["ex_dividend_date"].max() if len(d) else None, "| splits", s[["execution_date", "split_from", "split_to"]].to_dict("records") if len(s) else None)
