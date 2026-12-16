"""S02/S03: VAL for DEV survivors (Holm), then one-time HOLD for VAL survivors. Reads sealed S01 trades."""
import sys, pickle, numpy as np, pandas as pd
import features as FE
from evaluate import summarize, holm, PARTS
stage = sys.argv[1]  # VAL or HOLD
T = pd.read_parquet(FE.RAW / "trades_v1_all_SEALED.parquet")
F = pickle.load(open(FE.RAW / "F.pkl", "rb"))
univ = F["valid_day"] & (F["craw"] >= 3) & (F["adv20"] >= 1e6) & (F["hist"] >= 260); idx = univ.index
a, b = PARTS[stage]; pm = (idx >= a) & (idx <= b); ed, es = pm.sum(), int(univ[pm].to_numpy().sum())
prev = pd.read_csv(FE.ROOT / "results" / ("S01_dev_screen.csv" if stage == "VAL" else "S02_val.csv"))
ids = prev.loc[prev.fdr_pass if stage == "VAL" else prev.val_pass, "id"].tolist()
hz = dict(zip(prev.id, prev.hz)); rows = []
for i in ids:
    t = T[(T.hid == i) & (T.part == stage)]; s = summarize(t, hz[i], ed, es)
    # borrow stress for shorts: 20 bp/day instead of 2 bp/day
    s["mean_net_x_borrow20"] = s["mean_net_x"] - (18 * hz[i] / 1e4 if prev.set_index("id").dir[i] < 0 else 0)
    rows.append(dict(id=i, name=prev.set_index("id").name[i], dir=prev.set_index("id").dir[i], hz=hz[i], **s))
R = pd.DataFrame(rows)
if len(R):
    R[f"{stage.lower()}_pass"] = (R.mean_net_x > 0) & (holm(R.p_one.fillna(1).to_numpy(), 0.05) if stage == "VAL" else (R.p_one < 0.05))
R.to_csv(FE.ROOT / "results" / ("S02_val.csv" if stage == "VAL" else "S03_holdout.csv"), index=False)
print(R.round(4).T.to_string())
