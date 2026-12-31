"""E061 data: Binance spot daily klines for the USDT universe (resumable via the loader's per-symbol cache)."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data  # noqa: E402

d = json.loads((ROOT / "data" / "cache" / "binance_spot_first_months.json").read_text())
BAD = ("UP", "DOWN", "BULL", "BEAR")
ST = {"BUSD", "USDC", "TUSD", "PAX", "USDP", "DAI", "UST", "FDUSD", "USDS", "SUSD", "EUR", "GBP", "AUD"}
U = sorted(s for s, (a, b) in d.items() if s.endswith("USDT") and a and a <= "2022-09" and b >= "2018-01"
           and not s[:-4].endswith(BAD) and s[:-4] not in ST)
(ROOT / "data" / "cache" / "e061_universe.json").write_text(json.dumps(U))


def get(s):
    a = max(d[s][0], "2017-08")
    try:
        data.binance_monthly("spot_1d", s, a, "2023-01")
        return s, True
    except Exception as e:
        return s, str(e)[:60]


with ThreadPoolExecutor(12) as ex:
    for i, (s, ok) in enumerate(ex.map(get, U)):
        if i % 25 == 0 or ok is not True:
            print(i, s, ok, flush=True)
print("done", len(U))
