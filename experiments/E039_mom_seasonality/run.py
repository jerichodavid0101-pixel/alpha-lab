"""E039: momentum seasonality overlay (H040). Rules in prereg.md. Reuses E008's backtest."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("e008", ROOT / "experiments" / "E008_stock_reversal" / "run.py")
e008 = importlib.util.module_from_spec(spec); spec.loader.exec_module(e008)

ret, cl, dv = e008.load_panel()
QS = [1, 4, 7, 10]


def summ(x):
    m, t = e008.nw(x)
    return {"months": int(len(x)), "start": str(x.index[0].date()), "mean_pct": m * 100, "nw_t": t,
            "sharpe": float(x.mean() / x.std() * np.sqrt(12)), "mean_2013_22_pct": float(x.loc["2013":].mean()) * 100,
            "max_dd": float(((1 + x).cumprod() / (1 + x).cumprod().cummax() - 1).min())}


res = {}
for cost in (10, 20):
    df = e008.backtest(ret, cl, dv, top=1000, q=10, signal="mom", cost_bps=cost)
    net, gross = df.ls_net, df.ls_gross
    m = net.index.month
    # being flat saves that month's trading cost roughly; conservatively keep cost on re-entry by using net otherwise
    ov = net.where(~np.isin(m, QS), 0.0)
    if cost == 10:
        res["always_on"] = summ(net); res["V1"] = summ(ov)
        res["V2"] = summ(net.where(m != 1, 0.0))
        res["V3"] = summ(net.where(~np.isin(m, QS), -gross - (gross - net)))
        res["by_month_mean_pct"] = {int(k): float(v) * 100 for k, v in net.groupby(m).mean().items()}
    else:
        res["V4"] = summ(ov)
r = res["V1"]
res["reject"] = {"c1": r["nw_t"] < 2.0, "c2": r["sharpe"] - res["always_on"]["sharpe"] < 0.2,
                 "c3": r["mean_2013_22_pct"] <= 0, "c4": res["V4"]["mean_pct"] <= 0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E039.json").write_text(json.dumps(res, indent=1))
