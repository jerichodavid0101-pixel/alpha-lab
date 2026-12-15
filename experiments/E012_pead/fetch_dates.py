"""Fetch 8-K item 2.02 acceptance timestamps for panel firms from data.sec.gov submissions."""
import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab.data import UA, _log  # noqa: E402

p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[(p.date < "2023-01-01") & (p.close >= 5)]
p["dv"] = p.close * p.volume
top = p.groupby("date", group_keys=False).apply(lambda x: x.nlargest(1000, "dv"))
codes = set(top.code)
ins = pd.read_parquet(ROOT / "data" / "panels" / "insider_purchases_2006_2022.parquet", columns=["ISSUERCIK", "ISSUERTRADINGSYMBOL"])
ins["sym"] = ins.ISSUERTRADINGSYMBOL.str.upper().str.strip().str.replace(".", "-", regex=False)
m = ins.dropna().drop_duplicates(["ISSUERCIK", "sym"])
m = m[m.sym.isin(codes)]
ciks = sorted(set(m.ISSUERCIK))
print("ciks", len(ciks), "tickers covered", m.sym.nunique(), "of", len(codes), flush=True)
rows = []
s = requests.Session(); s.headers.update(UA)


def get(url):
    for i in range(4):
        try:
            r = s.get(url, timeout=30)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 404:
                return None
        except Exception:
            pass
        time.sleep(1 + 2 ** i)
    return None


def take(block, cik):
    f = pd.DataFrame({k: block.get(k, []) for k in ["form", "filingDate", "acceptanceDateTime", "items"]})
    f = f[f.form.isin(["8-K", "8-K/A"]) & f["items"].fillna("").str.contains("2.02")]
    f["cik"] = cik
    rows.append(f)


for i, c in enumerate(ciks):
    j = get(f"https://data.sec.gov/submissions/CIK{int(c):010d}.json")
    time.sleep(0.12)
    if not j:
        continue
    take(j["filings"]["recent"], c)
    for extra in j["filings"].get("files", []):
        k = get(f"https://data.sec.gov/submissions/{extra['name']}"); time.sleep(0.12)
        if k:
            take(k, c)
    if i % 200 == 0:
        print(i, flush=True)
df = pd.concat(rows, ignore_index=True)
df = df.merge(m.rename(columns={"ISSUERCIK": "cik"})[["cik", "sym"]], on="cik")
df.to_parquet(ROOT / "data" / "panels" / "earnings_8k202.parquet", compression="zstd")
_log("sec", "8-K item 2.02 submissions for panel CIKs", "https://data.sec.gov/submissions/", len(df))
print(df.shape)
