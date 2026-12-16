"""Fetch ALL 8-K filings (items + acceptance time) for the E012 CIK set from data.sec.gov submissions."""
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab.data import UA, _log  # noqa: E402

e = pd.read_parquet(ROOT / "data" / "panels" / "earnings_8k202.parquet", columns=["cik", "sym"])
m = e.drop_duplicates(["cik", "sym"])
ciks = sorted(set(m.cik))
print("ciks", len(ciks), flush=True)
s = requests.Session(); s.headers.update(UA)
rows = []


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
    f = f[f.form.isin(["8-K", "8-K/A"])]
    f["cik"] = cik
    rows.append(f)


CH = ROOT / "data" / "cache" / "sec8k_chunks"; CH.mkdir(parents=True, exist_ok=True)
for i, c in enumerate(ciks):
    if i % 250 == 0 and rows:
        pd.concat(rows, ignore_index=True).to_parquet(CH / f"upto_{i:05d}.parquet"); rows.clear()
    if (CH / f"upto_{(i // 250 + 1) * 250:05d}.parquet").exists():
        continue  # chunk already fetched in an earlier run (resume)
    j = get(f"https://data.sec.gov/submissions/CIK{int(c):010d}.json"); time.sleep(0.11)
    if not j:
        continue
    take(j["filings"]["recent"], c)
    for extra in j["filings"].get("files", []):
        k = get(f"https://data.sec.gov/submissions/{extra['name']}"); time.sleep(0.11)
        if k:
            take(k, c)
    if i % 250 == 0:
        print(i, flush=True)
if rows:
    pd.concat(rows, ignore_index=True).to_parquet(CH / "upto_final.parquet")
df = pd.concat([pd.read_parquet(f) for f in sorted(CH.glob("*.parquet"))], ignore_index=True)
df = df.drop_duplicates().merge(m, on="cik")
df = df[df.filingDate < "2023-01-01"]
df.to_parquet(ROOT / "data" / "panels" / "sec_8k_all_items.parquet", compression="zstd")
_log("sec", "all 8-K filings with items for panel CIKs", "https://data.sec.gov/submissions/", len(df))
print(df.shape)
