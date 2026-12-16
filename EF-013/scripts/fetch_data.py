"""EF-013 data fetch. Raw vendor data goes to EF-013/data/raw (gitignored, vendor terms);
hashes + row counts go to DATA_MANIFEST.md via manifest.json."""
import hashlib, json, sys, time
from pathlib import Path
import pandas as pd, requests
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab import data as D

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"; RAW.mkdir(parents=True, exist_ok=True)
man = {}
def save(name, df, src):
    p = RAW / f"{name}.parquet"; df.to_parquet(p)
    h = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    man[name] = dict(source=src, rows=len(df), first=str(df.index.min())[:10], last=str(df.index.max())[:10], sha256_16=h)
    print(name, man[name])

YT = ["IWM", "SPY", "VTWO", "IJR", "VB", "SCHA", "MDY", "IWN", "IWO", "TNA", "URTY", "QQQ", "DIA", "IVV",
      "^RUT", "^GSPC", "^VIX", "^VIX3M", "RTY=F", "ES=F", "HYG", "LQD", "TLT", "IEF", "UUP", "RSP", "XLF", "KRE"]
for t in YT:
    try: save("yahoo_" + t.replace("^", "IDX_").replace("=", "_"), D.yahoo(t, "1990-01-01"), "yahoo chart v8")
    except Exception as e: print("FAIL yahoo", t, e)
    time.sleep(0.5)
for t in ["IWM", "SPY", "IJR", "VTWO"]:
    try: save("eodhd_" + t, D.eodhd_eod(t + ".US", "1990-01-01"), "eodhd eod")
    except Exception as e: print("FAIL eodhd", t, e)
    try:
        dv = pd.DataFrame(D.eodhd_json(f"div/{t}.US", **{"from": "1990-01-01"}))
        dv["date"] = pd.to_datetime(dv["date"]); save("eodhd_div_" + t, dv.set_index("date"), "eodhd div")
    except Exception as e: print("FAIL eodhd div", t, e)
for t in ["iwm.us", "spy.us"]:
    try:
        r = requests.get(f"https://stooq.com/q/d/l/?s={t}&i=d", headers=D.UA, timeout=30)
        from io import StringIO
        df = pd.read_csv(StringIO(r.text)); df["Date"] = pd.to_datetime(df["Date"])
        save("stooq_" + t.split(".")[0].upper(), df.set_index("Date"), "stooq csv")
    except Exception as e: print("FAIL stooq", t, e)
for s in ["DGS10", "DGS2", "DGS3MO", "BAMLH0A0HYM2", "BAMLC0A0CM", "DTWEXBGS", "VIXCLS", "T10Y2Y", "NFCI"]:
    try:
        x = D.fred(s).to_frame(s); save("fred_" + s, x, "FRED fredgraph csv")
    except Exception as e: print("FAIL fred", s, e)
json.dump(man, open(RAW.parent / "manifest.json", "w"), indent=1)
