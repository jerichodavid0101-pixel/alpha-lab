"""E002: turn-of-month equity drift. Rules frozen in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab import data, evaluate as ev  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "results"
WINDOWS = {"W1": (["L", 1, 2, 3]), "W2": (["L", 1]), "W3": (["L-1", "L", 1, 2]), "W4": ([1, 2, 3])}


def tom_mask(idx: pd.DatetimeIndex, days, delay: int = 0) -> pd.Series:
    s = pd.Series(idx, index=idx)
    per = idx.to_period("M")
    k_end = s.groupby(per).cumcount(ascending=False).values  # 0 = L
    k_start = s.groupby(per).cumcount().values + 1            # 1 = first day
    m = np.zeros(len(idx), bool)
    for d in days:
        if d == "L":
            m |= k_end == 0
        elif d == "L-1":
            m |= k_end == 1
        else:
            m |= k_start == d
    if delay:
        m = m & ~(k_end == 0) if delay == 1 else m  # delayed: drop L
    return pd.Series(m, index=idx)


def diff_test(r: pd.Series, mask: pd.Series):
    r = r.dropna(); mask = mask.reindex(r.index).fillna(False).astype(float)
    import statsmodels.api as sm
    X = sm.add_constant(mask.values)
    fit = sm.OLS(r.values, X).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    return {"tom_mean_bp": float(r[mask == 1].mean() * 1e4), "other_mean_bp": float(r[mask == 0].mean() * 1e4),
            "diff_bp": float(fit.params[1] * 1e4), "nw_t": float(fit.tvalues[1]), "n_tom": int(mask.sum())}


def run_asset(tk, start="1950-01-01", field="adjclose"):
    px = data.yahoo(tk, start)[field]
    px = ev.discovery(px)
    r = px.pct_change().dropna()
    out = {}
    bh = ev.summarize(r)
    out["buy_hold"] = {k: bh[k] for k in ["start", "end", "sharpe", "cagr", "max_dd"]}
    for name, days in WINDOWS.items():
        m = tom_mask(px.index, days)
        w = m.astype(float).shift(-1).fillna(0)  # weight set at prior close to earn day in mask
        res = ev.evaluate(w, r, cost_bps=2.0, n_trials=ev.n_trials_so_far() + 4)
        res5 = ev.evaluate(w, r, cost_bps=5.0)
        out[name] = {"diff": diff_test(r, m), "net2": res["stats_net"], "net5_sharpe": res5["stats_net"]["sharpe"],
                     "breakeven_bps": ev.breakeven_cost_bps(res["gross"], res["turnover"])}
        if name == "W1":
            half = r.index >= "2008-01-01"
            out[name]["first_half"] = diff_test(r[~half], m)
            out[name]["second_half"] = diff_test(r[half], m)
            md = tom_mask(px.index, [1, 2, 3])
            wd = md.astype(float).shift(-1).fillna(0)
            out[name]["delayed_entry_diff"] = diff_test(r, md)
            out[name]["by_decade"] = {f"{d}s": diff_test(r[(r.index.year // 10 * 10) == d], m)["diff_bp"]
                                      for d in sorted(set(r.index.year // 10 * 10))}
    return out


if __name__ == "__main__":
    res = {"SPY": run_asset("SPY", "1993-01-01"),
           "GSPC_1950_1992": None, "IWM": run_asset("IWM"), "EFA": run_asset("EFA"), "EWJ": run_asset("EWJ"),
           "QQQ": run_asset("QQQ")}
    g = data.yahoo("^GSPC", "1950-01-01")["close"]
    g = g[g.index < "1993-01-01"]; rg = g.pct_change().dropna()
    res["GSPC_1950_1992"] = {"W1_diff": diff_test(rg, tom_mask(g.index, WINDOWS["W1"]))}
    OUT.mkdir(exist_ok=True)
    (OUT / "E002.json").write_text(json.dumps(res, indent=1, default=str))
    for k, d in res.items():
        print("==", k)
        for v, s in d.items():
            if isinstance(s, dict) and "diff" in s:
                print(f"  {v}: diff={s['diff']['diff_bp']:.2f}bp t={s['diff']['nw_t']:.2f} tom={s['diff']['tom_mean_bp']:.2f} oth={s['diff']['other_mean_bp']:.2f} | {ev.fmt(s['net2'])} | s5={s['net5_sharpe']:.2f} be={s['breakeven_bps']:.1f}")
                for kk in ["first_half", "second_half", "delayed_entry_diff"]:
                    if kk in s: print(f"     {kk}: diff={s[kk]['diff_bp']:.2f} t={s[kk]['nw_t']:.2f}")
                if "by_decade" in s: print("     decades:", {a: round(b, 1) for a, b in s["by_decade"].items()})
            else:
                print(" ", v, s)
