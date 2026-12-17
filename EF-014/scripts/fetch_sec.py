"""Free SEC EDGAR bulk data for EF-014 batch v2: Insider Transactions Data Sets (Forms 3/4/5) and
Financial Statement Data Sets (XBRL), quarterly zips 2017Q1+. SEC requires a declared contact in the
User-Agent: set SEC_CONTACT_EMAIL in the environment (never hardcoded). Max ~2 requests/s (SEC limit 10/s)."""
import os, sys, time
from pathlib import Path
import requests
RAW = Path(os.environ.get("EF014_RAW", Path(__file__).resolve().parents[1] / "data" / "raw")) / "sec"; RAW.mkdir(parents=True, exist_ok=True)
CONTACT = os.environ.get("SEC_CONTACT_EMAIL")
if not CONTACT: sys.exit("SEC_CONTACT_EMAIL is not set; SEC rejects undeclared automated requests")
H = {"User-Agent": f"EF-014 research {CONTACT}", "Accept-Encoding": "gzip, deflate"}
def quarters(a=2017, b=2026):
    for y in range(a, b + 1):
        for q in range(1, 5): yield y, q
def get(url, out):
    if out.exists() and out.stat().st_size > 1000: return "cached"
    r = requests.get(url, headers=H, timeout=300)
    if r.status_code != 200: return f"HTTP {r.status_code}"
    out.write_bytes(r.content); time.sleep(0.5); return f"{len(r.content)/1e6:.1f} MB"
def nt_index(y, q):
    """EDGAR quarterly form index -> only NT 10-K / NT 10-Q rows (needed for H60; NT notices are not XBRL filings)."""
    out = RAW / f"ntidx_{y}q{q}.tsv"
    if out.exists(): return "cached"
    r = requests.get(f"https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/form.idx", headers=H, timeout=300)
    if r.status_code != 200: return f"HTTP {r.status_code}"
    rows = [l for l in r.text.splitlines() if l.startswith("NT 10-K ") or l.startswith("NT 10-Q ")]
    out.write_text("\n".join(rows) + "\n"); time.sleep(0.5); return f"{len(rows)} NT rows"
if __name__ == "__main__":
    if "--nt-only" in sys.argv:
        for y, q in quarters(): print(y, q, "nt", nt_index(y, q), flush=True)
        sys.exit()
    for y, q in quarters():
        print(y, q, "nt", nt_index(y, q), flush=True)
        print(y, q, "insider", get(f"https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip", RAW / f"insider_{y}q{q}.zip"), flush=True)
        print(y, q, "fsds", get(f"https://www.sec.gov/files/dera/data/financial-statement-data-sets/{y}q{q}.zip", RAW / f"fsds_{y}q{q}.zip"), flush=True)
