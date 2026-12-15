"""E015: vol-managed exposure. Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

ASSETS = ["SPY", "EFA", "IWM", "TLT", "GLD", "HYG"]
R = ev.discovery(data.yahoo_panel(ASSETS, start="1993-01-01")).pct_change()


def span(y, x):
    d = pd.concat([y.rename("y"), x.rename("x")], axis=1, sort=True).dropna()
    f = sm.OLS(d.y, sm.add_constant(d.x)).fit(cov_type="HAC", cov_kwds={"maxlags": 10})
    return float(f.params["const"] * 252), float(f.tvalues["const"])


def sigma(r, kind):
    if kind == "V1": return r.rolling(21).std() * np.sqrt(252)
    if kind == "V2": return r.rolling(63).std() * np.sqrt(252)
    if kind == "V3": return np.sqrt((r ** 2).ewm(alpha=0.06).mean() * 252)
    if kind == "V4": return np.sqrt((r.clip(upper=0) ** 2).rolling(21).mean() * 252) * np.sqrt(2)


res = {}
for k in ["V1", "V2", "V3", "V4"]:
    man, un, per = {}, {}, {}
    for a in ASSETS:
        r = R[a].dropna()
        s = sigma(r, k)
        lr = s.expanding(252).mean()
        w = (lr / s).clip(upper=1.5).dropna()
        to = w.diff().abs().fillna(0)
        m = (w.shift(1) * r - to.shift(1) * 2e-4).dropna()
        u = r.reindex(m.index)
        man[a], un[a] = m, u
        al, t = span(m, u)
        per[a] = {"alpha_ann": al, "t": t, "sharpe_m": float(m.mean() / m.std() * np.sqrt(252)),
                  "sharpe_u": float(u.mean() / u.std() * np.sqrt(252)), "start": str(m.index[0].date())}
    M, U = pd.DataFrame(man), pd.DataFrame(un)
    scale = 1 / (U.rolling(252).std().shift(1) * np.sqrt(252))
    pm = (M * scale).mean(axis=1, skipna=True).dropna(); pu = (U * scale).mean(axis=1, skipna=True).reindex(pm.index)
    al, t = span(pm, pu); al2, t2 = span(pm.loc["2013":], pu.loc["2013":])
    ex = ~pm.index.year.isin([2008, 2020]); al3, t3 = span(pm[ex], pu[ex])
    res[k] = {"per_asset": per, "n_assets_t_ge_1_5": int(sum(v["t"] >= 1.5 for v in per.values())),
              "portfolio_alpha": [al, t], "portfolio_2013_2022": [al2, t2], "portfolio_ex_2008_2020": [al3, t3],
              "portfolio_sharpe_m": float(pm.mean() / pm.std() * np.sqrt(252)), "portfolio_sharpe_u": float(pu.mean() / pu.std() * np.sqrt(252))}
    print(k, json.dumps({x: res[k][x] for x in res[k] if x != "per_asset"}), {a: round(v["t"], 2) for a, v in per.items()})
(ROOT / "results" / "E015.json").write_text(json.dumps(res, indent=1))
