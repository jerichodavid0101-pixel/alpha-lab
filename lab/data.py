"""Free-data loaders with a local cache (data/cache, not committed).

Every loader records provenance (source URL, fetch time UTC, rows) to
data/PROVENANCE.csv, which IS committed.
"""
from __future__ import annotations

import csv
import io
import os
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "cache"
PROV = ROOT / "data" / "PROVENANCE.csv"
UA = {"User-Agent": "alpha-lab research client (contact: research@example.org)"}
MAX_AGE_H = 20  # refetch cache older than this


def _log(source: str, key: str, url: str, rows: int) -> None:
    PROV.parent.mkdir(parents=True, exist_ok=True)
    new = not PROV.exists()
    with PROV.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["fetched_utc", "source", "key", "url", "rows"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), source, key, url, rows])


def _cached(name: str):
    p = CACHE / f"{name}.parquet"
    if p.exists() and (time.time() - p.stat().st_mtime) < MAX_AGE_H * 3600:
        return pd.read_parquet(p)
    return None


def _save(name: str, df: pd.DataFrame) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    df.to_parquet(CACHE / f"{name}.parquet")


def _get(url: str, params=None, tries: int = 4) -> requests.Response:
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=30)
            if r.status_code == 200:
                return r
            last = RuntimeError(f"HTTP {r.status_code} for {url}")
        except requests.RequestException as e:  # network hiccup
            last = e
        time.sleep(2 ** i)
    raise last  # type: ignore[misc]


def yahoo(ticker: str, start: str = "1990-01-01", interval: str = "1d") -> pd.DataFrame:
    """Daily OHLCV + split/dividend adjusted close from Yahoo's chart API.

    Columns: open high low close adjclose volume. Index: date (exchange-local).
    Note: Yahoo adjclose is back-adjusted with today's information (dividends);
    fine for total-return series, NOT a point-in-time price for level-based rules.
    """
    # Cache key has no start date, so always fetch the full history and slice on return. (Before
    # 2026-12-16 the first caller's start was cached and later callers asking for earlier data got a
    # truncated series; see results/E030.md.)
    name = f"yahoo_full_{ticker.replace('^', 'IDX_').replace('=', '_')}_{interval}"
    df = _cached(name)
    if df is not None:
        return df[df.index >= pd.Timestamp(start)]
    p1 = int(pd.Timestamp("1900-01-01", tz="UTC").timestamp())  # negative epoch ok for Yahoo
    p2 = int(time.time())
    params = {"period1": p1, "period2": p2, "interval": interval, "events": "div,splits", "includeAdjustedClose": "true"}
    for host in ["query1", "query2", "query1"]:  # fall back on 429 rate limits
        url = f"https://{host}.finance.yahoo.com/v8/finance/chart/{ticker}"
        try:
            r = _get(url, params=params)
            break
        except RuntimeError:
            time.sleep(10)
    else:
        raise RuntimeError(f"yahoo {ticker} failed on all hosts")
    res = r.json()["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"])
    tz = res["meta"].get("exchangeTimezoneName", "America/New_York")
    idx = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(tz).normalize().tz_localize(None)
    df = pd.DataFrame({"open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"],
                       "adjclose": adj, "volume": q["volume"]}, index=idx)
    df.index.name = "date"
    df = df[~df.index.duplicated(keep="last")].dropna(subset=["close"]).astype(float)
    _save(name, df)
    _log("yahoo", ticker, url, len(df))
    return df[df.index >= pd.Timestamp(start)]


def yahoo_panel(tickers, field: str = "adjclose", start: str = "1990-01-01") -> pd.DataFrame:
    out = {}
    for t in tickers:
        try:
            out[t] = yahoo(t, start)[field]
        except Exception as e:  # keep going, caller sees missing column
            print(f"[data] yahoo {t} failed: {e}")
    return pd.DataFrame(out).sort_index()


def fred(series: str) -> pd.Series:
    """FRED series via the public fredgraph CSV endpoint (no key).

    WARNING: this is the latest vintage, not point-in-time. For revised macro
    series (GDP, payrolls, CPI) use ALFRED vintages or release-date lags.
    Market series (yields, spreads) are not revised and are fine.
    """
    name = f"fred_{series}"
    df = _cached(name)
    if df is not None:
        return df[series]
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
    r = _get(url)
    df = pd.read_csv(io.StringIO(r.text))
    df.columns = ["date", series]
    df["date"] = pd.to_datetime(df["date"])
    df[series] = pd.to_numeric(df[series], errors="coerce")
    df = df.set_index("date")
    _save(name, df)
    _log("fred", series, url, len(df))
    return df[series]


def french(dataset: str = "F-F_Research_Data_Factors_daily") -> pd.DataFrame:
    """Kenneth French data library CSV zip -> first table, returns in decimals."""
    name = f"french_{dataset}"
    df = _cached(name)
    if df is not None:
        return df
    url = f"https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{dataset}_CSV.zip"
    r = _get(url)
    z = zipfile.ZipFile(io.BytesIO(r.content))
    txt = z.read(z.namelist()[0]).decode("latin-1").splitlines()
    start = next(i for i, l in enumerate(txt) if l.strip().startswith(",") or l.lower().startswith(",mkt"))
    rows = []
    header = [c.strip() for c in txt[start].split(",")]
    for l in txt[start + 1:]:
        parts = [p.strip() for p in l.split(",")]
        if len(parts) != len(header) or not parts[0].isdigit():
            if rows:
                break
            continue
        rows.append(parts)
    df = pd.DataFrame(rows, columns=["date"] + header[1:])
    fmt = "%Y%m%d" if len(rows[0][0]) == 8 else "%Y%m"
    df["date"] = pd.to_datetime(df["date"], format=fmt)
    df = df.set_index("date").astype(float) / 100.0
    _save(name, df)
    _log("french", dataset, url, len(df))
    return df


def sec_json(url: str) -> dict:
    """SEC EDGAR JSON (data.sec.gov / www.sec.gov). Respect 10 req/s."""
    time.sleep(0.15)
    r = _get(url)
    return r.json()


# ---------------------------------------------------------------------------
# Paid sources Jericho already subscribes to. Keys come ONLY from environment
# variables set in the cloud environment settings; never write keys to files,
# logs, commits or provenance (URLs below are logged without the key).

def _key(name: str) -> str:
    k = os.environ.get(name)
    if not k:
        raise RuntimeError(f"{name} not set in the environment (see DATA_SOURCES.md)")
    return k


def eodhd_eod(symbol: str, start: str = "1990-01-01") -> pd.DataFrame:
    """EODHD end-of-day prices incl. delisted tickers, e.g. 'AAPL.US'."""
    # Cache key has no start date: always fetch full history and slice (same fix as yahoo(), 2026-12-16).
    name = f"eodhd_full_{symbol.replace('.', '_')}"
    df = _cached(name)
    if df is not None:
        return df[df.index >= pd.Timestamp(start)]
    url = f"https://eodhd.com/api/eod/{symbol}"
    r = _get(url, params={"api_token": _key("EODHD_API_KEY"), "fmt": "json", "from": "1990-01-01"})
    df = pd.DataFrame(r.json())
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date").rename(columns={"adjusted_close": "adjclose"}).astype(float)
    _save(name, df)
    _log("eodhd", symbol, url, len(df))
    return df[df.index >= pd.Timestamp(start)]


def eodhd_json(path: str, **params) -> object:
    """Generic EODHD endpoint, e.g. eodhd_json('exchange-symbol-list/US', delisted=1)."""
    url = f"https://eodhd.com/api/{path}"
    params.update({"api_token": _key("EODHD_API_KEY"), "fmt": "json"})
    r = _get(url, params=params)
    _log("eodhd", path, url, -1)
    return r.json()


def massive_aggs(ticker: str, start: str, end: str, mult: int = 1, span: str = "day") -> pd.DataFrame:
    """Massive (formerly Polygon.io) aggregate bars, e.g. span='minute'."""
    url = f"https://api.massive.com/v2/aggs/ticker/{ticker}/range/{mult}/{span}/{start}/{end}"
    rows, nxt = [], url
    params = {"adjusted": "true", "sort": "asc", "limit": 50000, "apiKey": _key("MASSIVE_API_KEY")}
    while nxt:
        r = _get(nxt, params=params)
        j = r.json()
        rows += j.get("results", [])
        nxt = j.get("next_url")
        params = {"apiKey": params["apiKey"]}
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["ts"] = pd.to_datetime(df["t"], unit="ms", utc=True).dt.tz_convert("America/New_York")
    df = df.set_index("ts").rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume", "vw": "vwap"})
    _log("massive", f"{ticker}:{mult}{span}:{start}:{end}", url, len(df))
    return df[[c for c in ["open", "high", "low", "close", "volume", "vwap"] if c in df]]


def binance_monthly(kind: str, symbol: str, start: str, end_excl: str = "2023-01") -> pd.DataFrame:
    """Binance public-data monthly zips (data.binance.vision).

    kind: 'spot_1d' | 'perp_1d' | 'spot_1h' | 'funding'. Only months < end_excl are downloaded by default, so
    holdout data is never fetched unless explicitly requested.
    """
    name = f"binance_{kind}_{symbol}_{start}_{end_excl}"
    df = _cached(name)
    if df is not None:
        return df
    base = "https://data.binance.vision/data/"
    path = {"spot_1d": f"spot/monthly/klines/{symbol}/1d/{symbol}-1d-{{m}}.zip",
            "perp_1d": f"futures/um/monthly/klines/{symbol}/1d/{symbol}-1d-{{m}}.zip",
            "spot_1h": f"spot/monthly/klines/{symbol}/1h/{symbol}-1h-{{m}}.zip",
            "funding": f"futures/um/monthly/fundingRate/{symbol}/{symbol}-fundingRate-{{m}}.zip"}[kind]
    frames = []
    for m in pd.period_range(start, pd.Period(end_excl, "M") - 1, freq="M"):
        url = base + path.format(m=str(m))
        try:
            r = _get(url, tries=2)
        except Exception:
            continue
        z = zipfile.ZipFile(io.BytesIO(r.content))
        raw = z.read(z.namelist()[0]).decode()
        first = raw.splitlines()[0]
        hdr = 0 if not first[0].isdigit() else None
        frames.append(pd.read_csv(io.StringIO(raw), header=hdr))
    if not frames:
        raise RuntimeError(f"no binance data for {kind} {symbol}")
    if kind == "funding":
        df = pd.concat(frames)
        df.columns = ["calc_time", "funding_interval_hours", "last_funding_rate"][: df.shape[1]]
        df["ts"] = pd.to_datetime(df["calc_time"], unit="ms", utc=True)
        df = df.set_index("ts")[["last_funding_rate"]].astype(float)
    else:
        cols = ["open_time", "open", "high", "low", "close", "volume", "close_time", "qv", "n", "tbv", "tbqv", "ig"]
        fr = []
        for f_ in frames:
            f_ = f_.iloc[:, :12]; f_.columns = cols; fr.append(f_)
        df = pd.concat(fr)
        ot = pd.to_numeric(df["open_time"])
        ot = ot.where(ot < 1e14, ot // 1000)  # some spot files use microseconds
        ts = pd.to_datetime(ot, unit="ms", utc=True).dt.tz_localize(None)
        df.index = ts if kind.endswith("_1h") else ts.dt.normalize()
        df = df[["open", "high", "low", "close", "volume", "qv"]].astype(float)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    _save(name, df)
    _log("binance", f"{kind}:{symbol}:{start}..{end_excl}", base + path, len(df))
    return df
