"""Survivorship-free monthly US stock panel from EODHD bulk end-of-day snapshots.

Each month-end bulk call costs 100 EODHD API calls (plan limit 100k/day). The built panel is saved to
data/panels/us_monthly.parquet and committed, so later sessions do not spend quota again.
Discovery panel stops at 2022-12; the holdout extension is built only inside a holdout script.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import pandas as pd
import requests

from lab.data import _log

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "panels"


def _key():
    return os.environ["EODHD_API_KEY"]


def symbol_types() -> pd.DataFrame:
    rows = []
    for delisted in ["0", "1"]:
        r = requests.get("https://eodhd.com/api/exchange-symbol-list/US",
                         params={"api_token": _key(), "fmt": "json", "delisted": delisted}, timeout=120)
        df = pd.DataFrame(r.json()); df["delisted"] = delisted == "1"; rows.append(df)
    df = pd.concat(rows)
    df = df[df["Type"].eq("Common Stock") & df["Exchange"].isin(["NYSE", "NASDAQ", "AMEX", "NYSE ARCA", "NYSE MKT", "BATS"])]
    return df[["Code", "Name", "Exchange", "Isin", "delisted"]].drop_duplicates("Code")


def month_end_dates(start="2000-01", end="2022-12") -> list[str]:
    # use SPY trading calendar for last trading day of each month
    from lab.data import yahoo
    idx = yahoo("SPY", "1999-01-01").index
    s = pd.Series(idx, index=idx)
    me = s.groupby(idx.to_period("M")).max()
    return [d.strftime("%Y-%m-%d") for p, d in me.items() if pd.Period(start) <= p <= pd.Period(end)]


def build(start="2000-01", end="2022-12", out_name="us_monthly.parquet") -> pd.DataFrame:
    PANEL.mkdir(parents=True, exist_ok=True)
    tmp = ROOT / "data" / "cache" / "bulk"; tmp.mkdir(parents=True, exist_ok=True)
    types = symbol_types()
    keep = set(types["Code"])
    frames = []
    for d in month_end_dates(start, end):
        f = tmp / f"{d}.parquet"
        if f.exists():
            frames.append(pd.read_parquet(f)); continue
        for i in range(4):
            try:
                r = requests.get("https://eodhd.com/api/eod-bulk-last-day/US",
                                 params={"api_token": _key(), "fmt": "json", "date": d}, timeout=180)
                if r.status_code == 200:
                    break
            except requests.RequestException:
                pass
            time.sleep(2 ** i)
        df = pd.DataFrame(r.json())
        df = df[df["code"].isin(keep)][["code", "date", "close", "adjusted_close", "volume"]]
        df.to_parquet(f); frames.append(df)
    panel = pd.concat(frames, ignore_index=True)
    panel["date"] = pd.to_datetime(panel["date"])
    panel = panel.astype({"close": "float32", "adjusted_close": "float64", "volume": "float64"})
    panel.to_parquet(PANEL / out_name, compression="zstd")
    types.to_parquet(PANEL / "us_symbols.parquet", compression="zstd")
    _log("eodhd", f"bulk month-end {start}..{end}", "https://eodhd.com/api/eod-bulk-last-day/US", len(panel))
    return panel


if __name__ == "__main__":
    p = build()
    print(p.shape, p["date"].min(), p["date"].max(), p.groupby("date").size().describe())
