"""S04: screen batch v2 (H51-H62, SEC insider/filing mosaics) on DEV then VAL, per HYPOTHESES_V2_SPEC.md.
HOLD is never used for v2: the feature panel is cut at 2024-01-31 before any trade is computed, so no HOLD outcome
exists. DEV: n >= 100, mean net excess > 0, one-sided p <= 0.10/12 (Bonferroni over the batch).
VAL (DEV survivors only): mean > 0 and Holm-corrected one-sided p < 0.05 -> CANDIDATE.
Others: INCONCLUSIVE (DEV mean > 0 and DEV p < 0.10, forward tracked) else RETIRED.
VAL trades of DEV non-survivors are sealed in data/raw (not reported)."""
import pickle, sys, numpy as np, pandas as pd
import features as FE, events as EV, sec_features as SF, hypotheses_v2 as H2
from evaluate import Engine, summarize, holm, PARTS
CUT = "2024-01-31"; ALPHA = 0.10 / len(H2.H)
F = pickle.load(open(FE.RAW / "F.pkl", "rb"))
F = {k: (v.loc[:CUT] if isinstance(v, (pd.DataFrame, pd.Series)) else v) for k, v in F.items()}
fm = SF.SEC / "filing_metrics.parquet"
F = EV.add(F); F = SF.add(F, fsub=pd.read_parquet(fm) if fm.exists() else None); E = Engine(F)
pidx = {k: (E.idx >= a) & (E.idx <= b) for k, (a, b) in PARTS.items() if k != "HOLD"}
rows, allt = [], []
for h in H2.H:
    t = E.trades(h, h["fn"](F)); t = t[t.part.isin(["DEV", "VAL"])]; t["hid"] = h["id"]; allt.append(t)
    d = t[t.part == "DEV"]; s = summarize(d, h["horizon"], pidx["DEV"].sum(), int(E.univ[pidx["DEV"]].to_numpy().sum()))
    rows.append(dict(id=h["id"], name=h["name"], dir=h["dir"], hz=h["horizon"], **{f"dev_{k}": v for k, v in s.items()}))
    print(h["id"], s.get("n"), s.get("mean_net_x"), s.get("p_one"), flush=True)
T = pd.concat(allt); T.to_parquet(FE.RAW / "trades_v2_devval_SEALED.parquet")
R = pd.DataFrame(rows)
R["dev_pass"] = (R.dev_n >= 100) & (R.dev_mean_net_x > 0) & (R.dev_p_one <= ALPHA)
surv = R.loc[R.dev_pass, "id"].tolist(); vs = {}
for i in surv:
    hz = int(R.set_index("id").hz[i]); v = T[(T.hid == i) & (T.part == "VAL")]
    vs[i] = summarize(v, hz, pidx["VAL"].sum(), int(E.univ[pidx["VAL"]].to_numpy().sum()))
for k in ["n", "rate_per_1000", "coverage", "mean_net_x", "t_nw", "p_one", "win_x", "years_pos"]:
    R[f"val_{k}"] = R.id.map(lambda i: vs.get(i, {}).get(k, np.nan))
R["val_pass"] = False
if surv:
    ok = holm(np.nan_to_num(R.loc[R.dev_pass, "val_p_one"].to_numpy(float), nan=1.0), 0.05)
    R.loc[R.dev_pass, "val_pass"] = ok & (R.loc[R.dev_pass, "val_mean_net_x"] > 0).to_numpy()
def decide(r):
    if r.val_pass: return "CANDIDATE", "passed DEV Bonferroni 0.10/12 and VAL Holm 0.05"
    if r.dev_pass: return "INCONCLUSIVE", "passed DEV Bonferroni, failed VAL (Holm or sign)"
    if r.dev_n and r.dev_mean_net_x > 0 and r.dev_p_one < 0.10: return "INCONCLUSIVE", "right sign on DEV, p < 0.10 but not Bonferroni" + (" (n < 100)" if r.dev_n < 100 else "")
    if not r.dev_n or r.dev_mean_net_x <= 0: return "RETIRED", "DEV mean net excess <= 0" if r.dev_n else "no DEV trades"
    return "RETIRED", "DEV right sign but p >= 0.10"
R[["decision", "reason"]] = R.apply(lambda r: pd.Series(decide(r)), axis=1)
R.to_csv(FE.ROOT / "results" / "S04_v2_screen.csv", index=False)
print(R[["id", "dev_n", "dev_mean_net_x", "dev_t_nw", "dev_p_one", "val_n", "val_mean_net_x", "val_p_one", "decision"]].round(4).to_string())
