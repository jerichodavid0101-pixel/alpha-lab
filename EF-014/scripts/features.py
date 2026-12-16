"""EF-014 point-in-time features. Every feature at date t uses only bars <= t (and reference events
known by t). Signals fire after the close of t; trades enter at the open of t+1."""
import os
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; RAW = Path(os.environ.get("EF014_RAW", ROOT / "data" / "raw"))
def _w(k): return pd.read_parquet(RAW / "wide" / f"{k}.parquet")
def market_series(dates):
    rows = []
    for d in dates:
        f = RAW / "grouped" / f"{d:%Y-%m-%d}_a.parquet"
        a = pd.read_parquet(f); s = a.loc[a.ticker.isin(["SPY", "VIXY"]), ["ticker", "close"]]
        rows.append(dict(date=d, **{r.ticker: r.close for r in s.itertuples()}))
    m = pd.DataFrame(rows).set_index("date"); return m
def vix(dates):
    try:
        import sys; sys.path.insert(0, str(ROOT.parent)); from lab.data import yahoo
        v = yahoo("^VIX", "2015-01-01")["close"]; v.index = pd.to_datetime(v.index).tz_localize(None).normalize()
        v.to_frame("vix").to_parquet(RAW / "vix.parquet")
    except Exception as e:
        print("vix fetch failed, using cache", e); v = pd.read_parquet(RAW / "vix.parquet")["vix"]
    return v.reindex(dates).ffill()
def build(W=None):
    W = W or {k: _w(k) for k in ["open", "high", "low", "close", "volume", "vwap", "trades", "craw"]}
    o, h, l, c, v, vw, n, cr = (W[k] for k in ["open", "high", "low", "close", "volume", "vwap", "trades", "craw"])
    F = {}
    cp = c.shift(1)
    # guard against ticker reuse / bad prints: a day is invalid if close moves >5x or <1/5 vs prior (unadjusted event)
    jump = (c / cp > 5) | (c / cp < 0.2)
    F["valid_day"] = c.notna() & o.notna() & ~jump
    F["r1"] = c / cp - 1
    for k in [3, 5, 20, 60, 120, 252]: F[f"r{k}"] = c / c.shift(k) - 1
    F["gap"] = o / cp - 1
    rngabs = (h - l)
    F["clv"] = ((c - l) / rngabs.replace(0, np.nan)).clip(0, 1)
    tr = np.maximum(h, cp.fillna(h)) - np.minimum(l, cp.fillna(l))
    F["rng"] = rngabs / cp
    F["atr20"] = (tr / cp).rolling(20, min_periods=15).mean()
    vmed50 = v.shift(1).rolling(50, min_periods=30).median()
    F["vz"] = v / vmed50
    dv = cr * v; F["dv"] = dv
    F["adv20"] = dv.rolling(20, min_periods=15).mean(); F["adv5"] = dv.rolling(5).mean(); F["adv60"] = dv.rolling(60, min_periods=40).mean()
    ts = v / n.replace(0, np.nan); F["tsz"] = ts / ts.shift(1).rolling(50, min_periods=30).median()
    F["hi252"] = c / c.rolling(252, min_periods=240).max(); F["lo252"] = c / c.rolling(252, min_periods=240).min()
    F["newhi252"] = c >= c.shift(1).rolling(251, min_periods=240).max()
    F["hi120"] = c.shift(1).rolling(120, min_periods=110).max(); F["lo120"] = c.shift(1).rolling(120, min_periods=110).min()
    ma50 = c.rolling(50, min_periods=45).mean(); ma200 = c.rolling(200, min_periods=190).mean()
    F["ma50"], F["ma200"] = ma50, ma200
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
    F["rsi2"] = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    F["down_streak"] = _streak(F["r1"] < 0); F["up_streak"] = _streak(F["r1"] > 0)
    r1 = F["r1"]
    F["vol10"] = r1.rolling(10, min_periods=8).std(); F["vol20"] = r1.rolling(20, min_periods=15).std(); F["vol60"] = r1.rolling(60, min_periods=45).std()
    F["vol_ratio"] = F["vol10"] / F["vol60"]
    F["nr7"] = rngabs <= rngabs.rolling(7).min()
    F["vwap_dev"] = c / vw - 1
    F["body"] = (c - o).abs() / rngabs.replace(0, np.nan)
    F["craw"] = cr; F["c"] = c; F["o"] = o
    F["hist"] = c.notna().cumsum()
    # market context
    dates = c.index
    F["mkt_ew_r1"] = r1.where(F["valid_day"] & (F["adv20"] > 1e6)).clip(-0.5, 0.5).mean(axis=1)
    m = market_series(dates); F["spy"] = m["SPY"]; F["spy_r1"] = m["SPY"].pct_change(); F["spy_r5"] = m["SPY"].pct_change(5)
    F["vix"] = vix(dates); F["vix_r5"] = F["vix"] / F["vix"].shift(5) - 1
    liq = F["adv20"] > 1e6
    F["breadth50"] = ((c > ma50) & liq).sum(axis=1) / liq.sum(axis=1)
    return F
def _streak(bdf):
    b = bdf.fillna(False).to_numpy(); out = np.zeros(b.shape, dtype="int16")
    for i in range(1, b.shape[0]): out[i] = np.where(b[i], out[i - 1] + 1, 0)
    out[0] = b[0]; return pd.DataFrame(out, index=bdf.index, columns=bdf.columns)
