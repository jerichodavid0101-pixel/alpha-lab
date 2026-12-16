"""EF-013-W01: anatomy of all 451 V1.0 trades; winners vs losers on pre-entry features.
Discriminators are ranked on DEV only, then their sign is checked on VAL+HOLD+EXPOSED (no re-selection)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
import statsmodels.api as sm
base = F.rel <= -0.01
FE = ["ret_a", "ret_b", "rel", "rel_z60", "resid_z", "a_r3", "a_r5", "a_r10", "a_r20", "a_r60", "rel_r5", "rel_r20", "rel_r60", "a_relvol", "b_relvol",
      "a_clv", "b_clv", "a_intraday", "a_gap_t", "vix", "vix_chg", "vix_r5", "vix_term", "credit_r1", "credit_r5", "ig_r5", "y10_chg1", "y10_chg5", "y2_chg1",
      "uup_r5", "breadth_r1", "kre_rel1", "a_ma200", "b_ma200", "a_dd252", "a_low20", "a_vol20", "atr14_pct", "corr60", "beta60", "dow", "tdays_to_me"]
J = F.loc[base, FE + ["trade_date", "gap", "oc", "mfe", "mae", "o_c3", "o_c5", "part", "next_absret"]].copy()
J["net"] = J.oc - 0.001
J["cat"] = pd.cut(J.net, [-1, -0.02, -0.0025, 0.0025, 0.02, 1], labels=["catastrophic_loser", "ordinary_loser", "breakeven", "ordinary_winner", "exceptional_winner"])
J.to_csv(ROOT / "TRADE_JOURNAL.csv", float_format="%.6f")
out = []; P = lambda s: (print(s), out.append(str(s)))
P(J.groupby(["part", "cat"], observed=False).size().unstack().to_string())
med = J.groupby("cat", observed=False)[FE].median().T
P("\n## Median pre-entry features by category (all periods)\n" + med.round(4).to_string())
# univariate rank on DEV: Spearman corr of feature with net; then check sign out of DEV
from scipy.stats import spearmanr
rows = []
for f in FE:
    d = J[J.part == "DEV"][[f, "net"]].dropna(); o = J[J.part != "DEV"][[f, "net"]].dropna()
    if len(d) < 30: continue
    r1, p1 = spearmanr(d[f], d.net); r2, p2 = spearmanr(o[f], o.net)
    # catastrophic-loss discrimination: feature mean in catastrophic vs exceptional winners (DEV)
    rows.append((f, r1, p1, r2, p2, len(o)))
R = pd.DataFrame(rows, columns=["feature", "rho_DEV", "p_DEV", "rho_OOS", "p_OOS", "n_OOS"]).sort_values("p_DEV")
R["sign_holds"] = np.sign(R.rho_DEV) == np.sign(R.rho_OOS)
P("\n## Univariate Spearman rank correlation with trade net return (DEV ranked; OOS = 2013-2026)\n" + R.round(3).to_string(index=False))
top = R[R.p_DEV < 0.10]
P(f"\nDEV features with p<0.10: {len(top)}; sign holds OOS: {int(top.sign_holds.sum())}; OOS p<0.05 with same sign: {int(((top.p_OOS<0.05)&top.sign_holds).sum())}")
P(f"Expected false positives at p<0.10 among {len(R)} features: {0.1*len(R):.1f}")
# ablation: OLS on DEV with top features, evaluate OOS correlation of fitted values
feats = list(top.feature)[:6]
if feats:
    d = J[J.part == "DEV"].dropna(subset=feats + ["net"]); o = J[J.part != "DEV"].dropna(subset=feats + ["net"])
    mu, sd = d[feats].mean(), d[feats].std()
    m = sm.OLS(d.net, sm.add_constant((d[feats] - mu) / sd)).fit(cov_type="HC1"); P("\n## DEV OLS (standardized)\n" + m.summary2().tables[1].round(4).to_string())
    pred = m.predict(sm.add_constant((o[feats] - mu) / sd)); P(f"OOS: corr(pred, net) {np.corrcoef(pred, o.net)[0,1]:+.3f}, n {len(o)}; top-half pred mean net {o.net[pred > pred.median()].mean()*100:+.3f}% vs bottom-half {o.net[pred <= pred.median()].mean()*100:+.3f}%")
    for f in feats:
        rest = [x for x in feats if x != f]
        if not rest: continue
        m2 = sm.OLS(d.net, sm.add_constant((d[rest] - mu[rest]) / sd[rest])).fit(); p2 = m2.predict(sm.add_constant((o[rest] - mu[rest]) / sd[rest]))
        P(f"  ablate {f:12s}: OOS corr without it {np.corrcoef(p2, o.net)[0,1]:+.3f}")
# catastrophic losers: can any single pre-entry rule cut them while keeping exceptional winners? (DEV-ranked)
P("\n## Catastrophic-loss filters (DEV pick, OOS check). Kept share of exceptional winners vs catastrophic losers")
cands = []
for f in FE:
    for q in (0.2, 0.8):
        dd = J[J.part == "DEV"]; thr = dd[f].quantile(q)
        keep = dd[f] > thr if q == 0.2 else dd[f] < thr
        cat = (dd.cat == "catastrophic_loser"); ex = (dd.cat == "exceptional_winner")
        if cat.sum() == 0 or ex.sum() == 0: continue
        cands.append((f, q, thr, keep[cat].mean(), keep[ex].mean()))
C = pd.DataFrame(cands, columns=["feature", "q", "thr", "keep_cat_DEV", "keep_exc_DEV"]); C["score"] = C.keep_exc_DEV - C.keep_cat_DEV
C = C.sort_values("score", ascending=False).head(5)
for _, c in C.iterrows():
    oo = J[J.part != "DEV"]; keep = oo[c.feature] > c.thr if c.q == 0.2 else oo[c.feature] < c.thr
    P(f"{c.feature:12s} {'>' if c.q==0.2 else '<'} {c.thr:+.4f}: DEV keeps {c.keep_exc_DEV:.0%} exc winners / {c.keep_cat_DEV:.0%} cat losers | OOS keeps "
      f"{keep[oo.cat=='exceptional_winner'].mean():.0%} / {keep[oo.cat=='catastrophic_loser'].mean():.0%}; OOS mean net kept {oo.net[keep].mean()*100:+.3f}% vs all {oo.net.mean()*100:+.3f}%")
P(f"\n## Volatility prediction (K: does the signal predict volatility rather than direction?)")
for p in ["DEV", "VAL", "HOLD", "EXPOSED"]:
    sd_ = F[(F.part == p)]; s_ = sd_[sd_.rel <= -0.01]; ms = sd_[(sd_.rel > -0.01)]
    P(f"{p}: next-day |IWM ret| after signal {s_.next_absret.mean()*100:.2f}% vs other days {ms.next_absret.mean()*100:.2f}% (ratio {s_.next_absret.mean()/ms.next_absret.mean():.2f}); "
      f"matched on SPY decile: {s_.next_absret.mean()*100 - matched(sd_.rel <= -0.01, 'next_absret', p)*100:+.2f} pp")
open(ROOT / "results" / "W01_winners_losers.md", "w").write("\n".join(out) + "\n")
