"""Build wide (date x ticker) matrices from Massive grouped daily bars. Universe = tickers ever typed CS/ADRC
in Massive reference (active + delisted). Adjusted = split-adjusted (not dividend). Raw kept for price filters."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; RAW = Path(os.environ.get("EF014_RAW", ROOT / "data" / "raw"))
def load(start=None):
    t = pd.read_parquet(RAW / "tickers.parquet"); ok = set(t.loc[t.type.isin(["CS", "ADRC"]), "ticker"])
    bad = set(t.loc[~t.type.isin(["CS", "ADRC"]) & t.active.fillna(False), "ticker"])  # symbol currently an ETF/warrant etc.
    ok -= bad
    fr = []
    for f in sorted((RAW / "grouped").glob("*_a.parquet")):
        d = f.name[:10]
        if start and d < start: continue
        a = pd.read_parquet(f); a = a[a.ticker.isin(ok)]
        r = pd.read_parquet(RAW / "grouped" / f"{d}_r.parquet")[["ticker", "close"]].rename(columns={"close": "craw"})
        a = a.merge(r, on="ticker", how="left"); a["date"] = pd.Timestamp(d); fr.append(a)
    df = pd.concat(fr, ignore_index=True)
    W = {c: df.pivot(index="date", columns="ticker", values=c).astype("float32") for c in ["open", "high", "low", "close", "volume", "vwap", "trades", "craw"]}
    return W
if __name__ == "__main__":
    W = load(); P = ROOT / "data" / "raw" / "wide"; P.mkdir(exist_ok=True)
    for k, v in W.items(): v.to_parquet(P / f"{k}.parquet")
    print({k: v.shape for k, v in W.items()})
