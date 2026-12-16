"""EF-014 data fetch: Massive (Polygon) grouped daily bars for ALL US stocks (point-in-time universe,
includes later-delisted names), ticker reference (type filter), short interest, dividends, splits.
Raw vendor data -> EF-014/data/raw (gitignored). Usage: fetch_panel.py [start] [end]  (incremental)."""
import os, sys, time, json, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, requests
RAW = Path(os.environ.get("EF014_RAW", Path(__file__).resolve().parents[1] / "data" / "raw")); RAW.mkdir(parents=True, exist_ok=True)
K = os.environ["MASSIVE_API_KEY"]; B = "https://api.massive.com"
S = requests.Session()
def get(url, params=None):
    p = dict(params or {}); p["apiKey"] = K
    for i in range(6):
        try:
            r = S.get(url, params=p, timeout=60)
            if r.status_code == 200: return r.json()
            if r.status_code in (403,) : return {"_err": r.status_code, "text": r.text[:200]}
        except Exception as e: pass
        time.sleep(2 * (i + 1))
    raise RuntimeError(url)
def paged(path, params):
    out, url, p = [], B + path, params
    while url:
        j = get(url, p); out += j.get("results", []) or []; url = j.get("next_url"); p = {}
    return out
def day(d, adj):
    f = RAW / "grouped" / f"{d}_{'a' if adj else 'r'}.parquet"
    if f.exists(): return
    j = get(f"{B}/v2/aggs/grouped/locale/us/market/stocks/{d}", {"adjusted": str(adj).lower()})
    df = pd.DataFrame(j.get("results") or [])
    if df.empty: return
    df = df.rename(columns={"T": "ticker", "o": "open", "h": "high", "l": "low", "c": "close", "v": "volume", "vw": "vwap", "n": "trades"}).drop(columns=["t"], errors="ignore")
    df.to_parquet(f)
if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "2016-12-19"; b = sys.argv[2] if len(sys.argv) > 2 else pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d")
    (RAW / "grouped").mkdir(exist_ok=True)
    days = [d.strftime("%Y-%m-%d") for d in pd.bdate_range(a, b)]
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda x: day(*x), [(d, adj) for d in days for adj in (True, False)]))
    print("grouped done", len(list((RAW / "grouped").glob("*_a.parquet"))), flush=True)
    if "--ref" in sys.argv or not (RAW / "tickers.parquet").exists():
        t = []
        for act in ("true", "false"): t += paged("/v3/reference/tickers", {"market": "stocks", "active": act, "limit": 1000})
        pd.DataFrame(t).to_parquet(RAW / "tickers.parquet"); print("tickers", len(t), flush=True)
    dv = paged("/v3/reference/dividends", {"ex_dividend_date.gte": "2016-01-01", "limit": 1000}); pd.DataFrame(dv).to_parquet(RAW / "dividends.parquet"); print("divs", len(dv), flush=True)
    sp = paged("/v3/reference/splits", {"execution_date.gte": "2016-01-01", "limit": 1000}); pd.DataFrame(sp).to_parquet(RAW / "splits.parquet"); print("splits", len(sp), flush=True)
    si = paged("/stocks/v1/short-interest", {"settlement_date.gte": "2016-01-01", "limit": 50000}); pd.DataFrame(si).to_parquet(RAW / "short_interest.parquet"); print("si", len(si), flush=True)
    man = {f.name: dict(bytes=f.stat().st_size, sha256_16=hashlib.sha256(f.read_bytes()).hexdigest()[:16]) for f in RAW.glob("*.parquet")}
    man["grouped_days"] = len(list((RAW / "grouped").glob("*_a.parquet"))); json.dump(man, open(RAW.parent / "manifest.json", "w"), indent=1)
