"""E006: Treasury month-end extension. Rules frozen in prereg.md."""
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402
_s = importlib.util.spec_from_file_location("e002", ROOT / "experiments" / "E002_turn_of_month" / "run.py")
e2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(e2)
tom_mask, diff_test = e2.tom_mask, e2.diff_test

WIN = {"W1": ["L-2", "L-1", "L"], "W2": ["L"], "W3": ["L-4", "L-3", "L-2", "L-1", "L"], "W4": ["L-2", "L-1", "L", 1]}


def mask(idx, days):
    s = pd.Series(idx, index=idx); per = idx.to_period("M")
    k_end = s.groupby(per).cumcount(ascending=False).values
    k_start = s.groupby(per).cumcount().values + 1
    m = pd.Series(False, index=idx)
    for d in days:
        if isinstance(d, str):
            k = 0 if d == "L" else int(d.split("-")[1])
            m |= k_end == k
        else:
            m |= k_start == d
    return m


def run(tk, start="1986-01-01", end="2022-12-31"):
    px = data.yahoo(tk, start)["adjclose"].loc[:end]
    px = ev.discovery(px); r = px.pct_change().dropna()
    out = {"sample": [str(r.index[0].date()), str(r.index[-1].date())]}
    for k, days in WIN.items():
        m = mask(px.index, days)
        w = m.astype(float).shift(-1).fillna(0)
        res = ev.evaluate(w, r, cost_bps=2.0, n_trials=ev.n_trials_so_far() + 4)
        o = {"diff": diff_test(r, m), "net2": res["stats_net"],
             "net5_sharpe": ev.evaluate(w, r, cost_bps=5.0)["stats_net"]["sharpe"],
             "breakeven_bps": ev.breakeven_cost_bps(res["gross"], res["turnover"])}
        if k == "W1":
            if r.index[-1].year >= 2013:
                o["2013_2022"] = diff_test(r.loc["2013":], m)
                o["2002_2012"] = diff_test(r.loc[:"2012"], m)
            mm = m.copy(); qmask = r.index.month.isin([2, 5, 8, 11])
            o["refunding_months_diff"] = diff_test(r[qmask], m)["diff_bp"]
            o["other_months_diff"] = diff_test(r[~qmask], m)["diff_bp"]
        out[k] = o
    return out


if __name__ == "__main__":
    res = {"TLT": run("TLT"), "VUSTX_pre2002": run("VUSTX", end="2002-06-30"), "IEF": run("IEF"), "SHY": run("SHY")}
    (ROOT / "results" / "E006.json").write_text(json.dumps(res, indent=1, default=str))
    for a, d in res.items():
        print("==", a, d["sample"])
        for k in WIN:
            o = d[k]
            print(f"  {k}: diff={o['diff']['diff_bp']:.2f}bp t={o['diff']['nw_t']:.2f} | {ev.fmt(o['net2'])} be={o['breakeven_bps']:.1f}")
            for kk in ["2002_2012", "2013_2022"]:
                if kk in o: print(f"     {kk}: diff={o[kk]['diff_bp']:.2f} t={o[kk]['nw_t']:.2f}")
            if "refunding_months_diff" in o: print(f"     refunding months {o['refunding_months_diff']:.2f} other {o['other_months_diff']:.2f}")
