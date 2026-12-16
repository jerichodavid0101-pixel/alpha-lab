"""EF-013-R02: baseline V1.0 robustness on full 2000-2026 (fixed rule; descriptive, no selection):
regimes, LOYO, outliers, placebo, cost grid, alt instruments (H family), leveraged ETF."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
from features import build
out = []
P = lambda *a: (print(*a), out.append(" ".join(str(x) for x in a)))
base = F.rel <= -0.01; g = F.loc[base, "oc"].dropna(); net = g - 0.001
EP = {"Dot-com bust 2000-06..2002-10": ("2000-06-01", "2002-10-09"), "Mid-2000s bull 2003-2007": ("2003-01-01", "2007-10-09"),
      "GFC 2007-10..2009-03": ("2007-10-10", "2009-03-09"), "Recovery 2009-03..2011-04": ("2009-03-10", "2011-04-30"),
      "Euro crisis 2011-05..2012-12": ("2011-05-01", "2012-12-31"), "Calm bull 2013-2014": ("2013-01-01", "2014-12-31"),
      "2015-16 turbulence": ("2015-06-01", "2016-02-29"), "2018 tightening": ("2018-01-01", "2018-12-31"),
      "COVID crash 2020-02..03": ("2020-02-19", "2020-03-23"), "COVID recovery 2020-03..2021-12": ("2020-03-24", "2021-12-31"),
      "2022 rate shock": ("2022-01-01", "2022-12-31"), "2023-2024": ("2023-01-01", "2024-12-31"), "2025-2026 (exposed)": ("2025-01-01", "2026-12-31")}
P("## Regimes (baseline V1.0, net 10bp)")
for k, (a, b) in EP.items():
    x = net[(net.index >= a) & (net.index <= b)]
    P(f"| {k} | n {len(x)} | mean {x.mean()*100:+.3f}% | win {(x>0).mean():.0%} | sum {x.sum()*100:+.1f}% |" if len(x) else f"| {k} | n 0 |")
for lab, msk in [("VIX<15", F.vix < 15), ("VIX 15-20", (F.vix >= 15) & (F.vix < 20)), ("VIX 20-30", (F.vix >= 20) & (F.vix < 30)), ("VIX>=30", F.vix >= 30)]:
    x = net[msk.reindex(net.index).fillna(False)]; P(f"| {lab} | n {len(x)} | mean {x.mean()*100:+.3f}% | t {metrics(x)['t']:.2f} |")
P("## Rolling 5-year mean net (decay check)")
for yy in range(2004, 2027, 2):
    x = net[(net.index.year > yy - 5) & (net.index.year <= yy)]; P(f"{yy-4}-{yy}: n {len(x)} mean {x.mean()*100:+.3f}%")
P("## Leave-one-year-out (2000-2026 pooled mean when each year removed): min/max")
lo = {yy: net[net.index.year != yy].mean() for yy in sorted(set(net.index.year))}
P(f"full {net.mean()*100:+.3f}%, LOYO min {min(lo.values())*100:+.3f}% (drop {min(lo, key=lo.get)}), max {max(lo.values())*100:+.3f}% (drop {max(lo, key=lo.get)})")
P("## Outliers")
for k in (1, 3, 5, 10):
    P(f"drop top {k}: {net.drop(net.nlargest(k).index).mean()*100:+.3f}% | drop worst {k}: {net.drop(net.nsmallest(k).index).mean()*100:+.3f}%")
P("## Placebo: 5000 random draws of the same number of days from 2000-2026 (IWM o->c, 10bp)")
pool = F.oc.dropna(); rng = np.random.default_rng(5); sims = np.array([pool.values[rng.integers(0, len(pool), len(g))].mean() - 0.001 for _ in range(5000)])
P(f"baseline {net.mean()*100:+.3f}% vs placebo mean {sims.mean()*100:+.3f}%, placebo 95th pct {np.percentile(sims,95)*100:+.3f}%, p(placebo>=baseline) {(sims >= net.mean()).mean():.3f}")
sd = F[(F.ret_b <= -0.01)].oc.dropna(); sims2 = np.array([sd.values[rng.integers(0, len(sd), len(g))].mean() - 0.001 for _ in range(5000)])
P(f"placebo restricted to SPY<=-1% days: mean {sims2.mean()*100:+.3f}% ; p(>=baseline) {(sims2 >= net.mean()).mean():.3f}")
P("## Full-sample metrics 2000-2026")
m = metrics(net, years_between("2000-05-26", "2026-12-14")); P({k: (round(v, 5) if isinstance(v, float) else v) for k, v in m.items()})
P(f"block-bootstrap (block 5 trades) 95% CI of mean: {tuple(round(v*100,3) for v in boot_ci(net, n=4000, block=5))}")
P(f"MFE mean {F.loc[base,'mfe'].mean()*100:+.2f}%  MAE mean {F.loc[base,'mae'].mean()*100:+.2f}%  MAE 5th pct {F.loc[base,'mae'].quantile(.05)*100:+.2f}%")
P("## Cost grid 2000-2026 (mean net per trade)")
P(" | ".join(f"{c}bp {(g - c/1e4).mean()*100:+.3f}%" for c in (1, 5, 10, 20, 30, 50)))
P("## Family H: same fixed V1.0 rule on other small/mid-cap instruments vs SPY (full history of each, net 10bp)")
for t in ["IJR", "VTWO", "VB", "SCHA", "MDY", "IWN", "IWO", "^RUT", "TNA", "URTY"]:
    try:
        Ft = build(t, "SPY") if t != "^RUT" else build("^RUT", "^GSPC")
        gt = Ft.loc[Ft.rel <= -0.01, "oc"].dropna() - 0.001
        pre = gt[gt.index < "2025-01-01"]; post = gt[gt.index >= "2025-01-01"]
        P(f"| {t} | {gt.index.min().date()} | n {len(pre)} pre-2025 mean {pre.mean()*100:+.3f}% t {metrics(pre)['t']:.2f} | 2025-26 n {len(post)} mean {post.mean()*100:+.3f}% |")
    except Exception as e: P(f"| {t} | FAIL {e} |")
P("Note: TNA/URTY are 3x/3x... (TNA 3x, URTY 3x) Russell 2000; signal computed on their own returns vs SPY, so the 1% threshold is not comparable; see H-lev below.")
# leveraged: IWM signal, trade TNA open->close
T = y("TNA"); tn = (T.close / T.open - 1).shift(-1).reindex(F.index); F["tna_oc"] = tn
x = F.loc[base, ["oc", "tna_oc"]].dropna(); P(f"## H-lev: IWM signal, trade TNA o->c ({x.index.min().date()}+): n {len(x)}, IWM mean {x.oc.mean()*100:+.3f}%, TNA mean {x.tna_oc.mean()*100:+.3f}% (ratio {x.tna_oc.mean()/x.oc.mean():.2f}x), TNA net 10bp {(x.tna_oc-0.001).mean()*100:+.3f}%, worst TNA {x.tna_oc.min()*100:.1f}%")
P(f"   intraday TNA/IWM beta (regression of TNA o->c on IWM o->c, signal days): {np.polyfit(x.oc, x.tna_oc, 1)[0]:.2f}")
open(ROOT / "results" / "R02_robustness.md", "w").write("\n".join(out) + "\n")
