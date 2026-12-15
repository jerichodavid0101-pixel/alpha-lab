"""E007: robustness of Treasury month-end effect. Criteria frozen in prereg.md."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402
_s = importlib.util.spec_from_file_location("e6", ROOT / "experiments" / "E006_treasury_monthend" / "run.py")
e6 = importlib.util.module_from_spec(_s); _s.loader.exec_module(e6)
mask, diff_test = e6.mask, e6.diff_test
W1 = ["L-2", "L-1", "L"]


def exdiv_free(d):
    ratio = d["adjclose"] / d["close"]
    ex = ratio.pct_change().abs() > 1e-4
    return ~(ex | ex.shift(-1, fill_value=False))


def main():
    out = {}
    # R1 futures, excluding roll months
    for tk in ["ZN=F", "ZB=F"]:
        d = ev.discovery(data.yahoo(tk, "2000-01-01"))
        r = d["close"].pct_change().dropna()
        m = mask(d.index, W1)
        keep = ~r.index.month.isin([2, 5, 8, 11])
        o = {"sample": [str(r.index[0].date()), str(r.index[-1].date())],
             "diff_ex_roll": diff_test(r[keep], m), "diff_all_months": diff_test(r, m),
             "2013_2022_ex_roll": diff_test(r[keep].loc["2013":], m)}
        w = (m & pd.Series(~d.index.month.isin([2, 5, 8, 11]), index=d.index)).astype(float).shift(-1).fillna(0)
        res = ev.evaluate(w, r, cost_bps=2.0)
        o["impl_ex_roll"] = {"net": res["stats_net"], "breakeven_bps": ev.breakeven_cost_bps(res["gross"], res["turnover"]),
                             "mean_net_bp_per_day_active": float(res["net"][w.shift(1).reindex(res["net"].index) > 0].mean() * 1e4)}
        out[tk] = o
    out["R2"] = "skipped: individual futures contracts not pulled from EODHD this shift (quota/format unknown)"
    # R3 other bond ETFs, ex-div days removed, total return
    for tk in ["LQD", "TIP", "GOVT", "AGG"]:
        d = ev.discovery(data.yahoo(tk, "2000-01-01"))
        r = d["adjclose"].pct_change(); keep = exdiv_free(d)
        rr = r[keep].dropna(); m = mask(d.index, W1)
        out[tk] = {"sample": [str(rr.index[0].date()), str(rr.index[-1].date())], "diff_exdiv_removed": diff_test(rr, m)}
    # R4 duration-hedged TLT - 9*SHY... scale by trailing 60d vol ratio (duration proxy), informative
    t = ev.discovery(data.yahoo("TLT", "2002-01-01")); s = ev.discovery(data.yahoo("SHY", "2002-01-01"))
    rt, rs = t["adjclose"].pct_change(), s["adjclose"].pct_change()
    beta = (rt.rolling(60).std() / rs.rolling(60).std()).shift(1)
    spread = (rt - beta * rs) / (1 + beta)
    keep = exdiv_free(t) & exdiv_free(s).reindex(t.index).fillna(False)
    out["R4_hedged"] = diff_test(spread[keep].dropna(), mask(t.index, W1))
    return out


if __name__ == "__main__":
    res = main()
    (ROOT / "results" / "E007.json").write_text(json.dumps(res, indent=1, default=str))
    for k, v in res.items():
        print(k, json.dumps(v, default=str)[:700])
