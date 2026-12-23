"""E053 data: Binance spot symbol list and first-listing months from the public S3 index."""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "cache" / "binance_spot_first_months.json"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
QUOTES = ("USDT", "BUSD", "BTC", "BNB")
sess = requests.Session()


def ls(prefix, marker=""):
    out, keys = [], []
    while True:
        r = sess.get(S3, params={"delimiter": "/", "prefix": prefix, "marker": marker}, timeout=60)
        r.raise_for_status()
        t = r.text
        out += re.findall(r"<Prefix>([^<]+)</Prefix></CommonPrefixes>", t)
        keys += re.findall(r"<Key>([^<]+)</Key>", t)
        nm = re.search(r"<NextMarker>([^<]+)</NextMarker>", t)
        if "<IsTruncated>true" in t:
            marker = nm.group(1) if nm else (keys[-1] if keys else out[-1])
        else:
            return out, keys


done = json.loads(OUT.read_text()) if OUT.exists() else {}
syms = [p.split("/")[-2] for p in ls("data/spot/monthly/klines/")[0]]
syms = [s for s in syms if s.endswith(QUOTES)]
print("symbols", len(syms), flush=True)
todo = [s for s in syms if s not in done]


def first_month(s):
    _, keys = ls(f"data/spot/monthly/klines/{s}/1d/")
    months = sorted(re.findall(r"-1d-(\d{4}-\d{2})\.zip$", "\n".join(keys), flags=re.M))
    return s, (months[0] if months else None), (months[-1] if months else None)


with ThreadPoolExecutor(16) as ex:
    for i, (s, a, b) in enumerate(ex.map(first_month, todo)):
        done[s] = [a, b]
        if i % 200 == 0:
            OUT.write_text(json.dumps(done)); print(i, flush=True)
OUT.write_text(json.dumps(done))
print("done", len(done))
