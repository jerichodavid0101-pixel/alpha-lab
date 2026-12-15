"""E014: Russell recon index-level effects. Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

rut = data.yahoo("^RUT", "1987-01-01")["close"]; spx = data.yahoo("^GSPC", "1987-01-01")["close"]
df = ev.discovery(pd.concat({"r": rut, "s": spx}, axis=1, sort=True).dropna())
cal = df.index
cost = 0.0008
rows = []
for y in range(1988, 2023):
    june = pd.date_range(f"{y}-06-01", f"{y}-06-30")
    lf = june[june.dayofweek == 4][-1]
    i = cal.searchsorted(lf, side="right") - 1  # last trading day <= last Friday
    may = cal[(cal.year == y) & (cal.month == 5)]
    if len(may) == 0 or i + 10 >= len(cal):
        continue
    ir = cal.get_loc(may[-1])
    def R(a, b):
        return (df.r.iloc[b] / df.r.iloc[a] - 1) - (df.s.iloc[b] / df.s.iloc[a] - 1)
    rows.append({"year": y, "recon": str(cal[i].date()), "V1": -R(i, i + 5) - cost, "V2": R(i - 1, i) - cost,
                 "V3": R(ir, i - 1) - cost, "V4": -R(i, i + 10) - cost})
D = pd.DataFrame(rows).set_index("year")
res = {"events": int(len(D))}
for k in ["V1", "V2", "V3", "V4"]:
    x = D[k]
    res[k] = {"mean_bp": float(x.mean() * 1e4), "t": float(x.mean() / x.std() * np.sqrt(len(x))),
              "pos_frac": float((x > 0).mean()), "mean_2008_2022_bp": float(x.loc[2008:].mean() * 1e4),
              "mean_1988_2007_bp": float(x.loc[:2007].mean() * 1e4)}
    print(k, json.dumps(res[k]))
res["by_year"] = D.round(5).to_dict(orient="index")
(ROOT / "results" / "E014.json").write_text(json.dumps(res, indent=1, default=str))
