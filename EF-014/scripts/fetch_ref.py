"""Parallel fetch of dividends / splits / short interest by month windows (Massive reference endpoints)."""
import sys, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from fetch_panel import paged, RAW
import os; START = os.environ.get("EF014_REF_START")
def months(a, b): return [(d.strftime("%Y-%m-%d"), (d + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d")) for d in pd.date_range(a, b, freq="MS")]
def run(name, path, field, a, b, limit):
    a = START or a
    with ThreadPoolExecutor(8) as ex:
        parts = list(ex.map(lambda w: paged(path, {f"{field}.gte": w[0], f"{field}.lte": w[1], "limit": limit}), months(a, b)))
    df = pd.DataFrame([r for p in parts for r in p]); df.to_parquet(RAW / f"{name}.parquet"); print(name, len(df), flush=True)
if __name__ == "__main__":
    end = sys.argv[1] if len(sys.argv) > 1 else "2027-03-31"
    run("splits", "/v3/reference/splits", "execution_date", "2016-01-01", end, 1000)
    run("short_interest", "/stocks/v1/short-interest", "settlement_date", "2016-01-01", end, 50000)
    run("dividends", "/v3/reference/dividends", "ex_dividend_date", "2016-01-01", end, 1000)
