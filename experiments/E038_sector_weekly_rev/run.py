"""E038: sector ETF weekly reversal (H018). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402


def nw(x, lags=2):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def run(sect, look=1, skip=False):
    P = ev.discovery(data.yahoo_panel(sect, start="1998-12-01"))
    first = {c: str(P[c].first_valid_index().date()) for c in sect}
    idx = P.index
    fri = P.groupby(idx.to_period("W-FRI")).tail(1).index
    rows = []; prev = pd.Series(0.0, index=sect)
    for i in range(look, len(fri) - 1):
        a, b, a0 = fri[i], fri[i + 1], fri[i - look]
        ent = idx[idx.get_loc(a) + 1] if skip else a
        if ent >= b:
            continue
        form = (P.loc[a] / P.loc[a0] - 1).dropna()
        hold = (P.loc[b] / P.loc[ent] - 1)
        ok = [c for c in form.index if pd.notna(hold.get(c))]
        if len(ok) < 6:
            continue
        o = form[ok].sort_values()
        w = pd.Series(0.0, index=sect); w[o.index[:3]] = 1 / 3; w[o.index[-3:]] = -1 / 3
        turn = (w - prev).abs().sum(); prev = w
        rows.append({"date": b, "net": float((w * hold.fillna(0)).sum() - turn * 3e-4), "turn": turn})
    return pd.DataFrame(rows).set_index("date"), first


SPDR = "XLB XLE XLF XLI XLK XLP XLU XLV XLY".split()
VAN = "VAW VDE VFH VIS VGT VDC VPU VHT VCR".split()
res = {}
for v, args in {"V1": (SPDR, 1), "V2": (SPDR, 2), "V3": (SPDR, 1, True), "V4": (VAN, 1)}.items():
    df, first = run(*args)
    m, t = nw(df.net)
    res[v] = {"weeks": len(df), "start": str(df.index[0].date()), "mean_bp": m * 1e4, "nw_t": t,
              "mean_2013_22_bp": float(df.net.loc["2013":].mean()) * 1e4, "t_2013_22": nw(df.net.loc["2013":])[1],
              "sharpe": float(df.net.mean() / df.net.std() * np.sqrt(52)), "avg_turnover": float(df.turn.mean()),
              "first_dates": first}
r = res["V1"]
res["reject"] = {"c1": r["nw_t"] < 2.0, "c2": r["mean_2013_22_bp"] <= 0, "c3": r["sharpe"] < 0.4, "c4": res["V4"]["mean_bp"] <= 0}
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "first_dates"} if k != "reject" else v for k, v in res.items()}, indent=1))
print(res["V1"]["first_dates"])
(ROOT / "results" / "E038.json").write_text(json.dumps(res, indent=1))
