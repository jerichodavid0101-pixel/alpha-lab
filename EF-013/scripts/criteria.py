"""Apply HYPOTHESES.md §1 criteria literally to one candidate mask on one partition."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
from scipy import stats
def dsr_trade(net, n_trials, trial_sr_std):
    r = np.asarray(net); n = len(r); sr = r.mean() / r.std(ddof=1); g = 0.5772156649
    emax = trial_sr_std * ((1 - g) * stats.norm.ppf(1 - 1 / n_trials) + g * stats.norm.ppf(1 - 1 / (n_trials * np.e)))
    sk, ku = stats.skew(r), stats.kurtosis(r, fisher=False)
    return float(stats.norm.cdf((sr - emax) * np.sqrt(n - 1) / np.sqrt(max(1e-12, 1 - sk * sr + (ku - 1) / 4 * sr ** 2))))
def trial_stats():
    L = pd.read_csv(LEDGER); L = L[L.partition == "DEV"]
    sr = (L.net_mean_10bp / (L.net_mean_10bp.abs() / L.t.abs().replace(0, np.nan) * np.sqrt(L.n))).replace([np.inf, -np.inf], np.nan).dropna()
    return len(L), float(sr.std())
def check(mask, part, ret="oc", cm=1.0, pooled_parts=None):
    r = evaluate(mask, ret, parts=[part], cost_mult=cm)[part]
    sel = mask.reindex(F.index).fillna(False) & (F.part == part); g = F.loc[sel, ret].dropna(); net = g - 0.001 * cm
    c = {}
    if r.get("n", 0) < 5:
        return r, {"1_n>=30": False}
    c["1_n>=30"] = r["n"] >= 30
    c["2_ci90_lo>0"] = r["ci90"][0] > 0
    c["3_net20>0"] = r["net_20bp"] > 0
    c["4a_xs_uncond>=10bp"] = r["excess_vs_uncond"] >= 0.001
    c["4b_xs_matched>=10bp"] = r["excess_vs_matched"] >= 0.001
    c["5a_ex_top3>0"] = r["net_ex_top3"] > 0
    c["5b_max_year_share<=50%"] = (r.get("max_year_share") or 9) <= 0.5
    if pooled_parts:
        s2 = mask.reindex(F.index).fillna(False) & F.part.isin(pooled_parts); net2 = F.loc[s2, ret].dropna() - 0.001 * cm
        nt, sd = trial_stats(); c["6_DSR>=0.90"] = dsr_trade(net2, nt, sd) >= 0.90; r["dsr"] = dsr_trade(net2, nt, sd); r["dsr_trials"] = nt; r["trial_sr_std"] = sd
    return r, c
