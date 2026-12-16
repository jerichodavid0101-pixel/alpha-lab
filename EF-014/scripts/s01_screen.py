"""S01: compute trades for all 50 v1 hypotheses; report DEV only (VAL/HOLD trades sealed in data/raw)."""
import pickle, sys, json, numpy as np, pandas as pd
import features as FE, events as EV, hypotheses as HY
from evaluate import Engine, summarize, bh, PARTS
F = pickle.load(open(FE.RAW / "F.pkl", "rb")); F = EV.add(F); E = Engine(F)
out = []; allt = []
for part in PARTS: pass
pidx = {k: (E.idx >= a) & (E.idx <= b) for k, (a, b) in PARTS.items()}
for h in HY.H:
    m = h["fn"](F); t = E.trades(h, m); t["hid"] = h["id"]; allt.append(t)
    elig = E.univ; dv = t[t.part == "DEV"]
    s = summarize(dv, h["horizon"], pidx["DEV"].sum(), int(elig[pidx["DEV"]].to_numpy().sum()))
    out.append(dict(id=h["id"], name=h["name"], dir=h["dir"], hz=h["horizon"], **s)); print(h["id"], s.get("n"), round(s.get("mean_net_x", np.nan) * 100, 3) if s.get("n") else "", flush=True)
pd.concat(allt).to_parquet(FE.RAW / "trades_v1_all_SEALED.parquet")
R = pd.DataFrame(out)
R["fdr_pass"] = False
ok = (R.n >= 100) & (R.mean_net_x > 0)
R.loc[ok, "fdr_pass"] = bh(R.loc[ok, "p_one"].fillna(1).to_numpy(), 0.10) if False else False
# BH is applied over all 50 tests (failing ones get p=1 if n<100 or mean<=0)
pp = np.where(ok, R.p_one.fillna(1), 1.0); R["fdr_pass"] = bh(pp, 0.10) & ok
R.to_csv(FE.ROOT / "results" / "S01_dev_screen.csv", index=False)
