"""Log Family H (V1.0 rule on other instruments, pre-2025 full history) into the ledger."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
from features import build
for i, t in enumerate(["IJR", "VTWO", "VB", "SCHA", "MDY", "IWN", "IWO", "^RUT"]):
    Ft = build(t, "SPY") if t != "^RUT" else build("^RUT", "^GSPC")
    g = Ft.loc[(Ft.rel <= -0.01) & (Ft.index < "2025-01-01"), "oc"].dropna(); net = g - 0.001
    m = metrics(net, years_between(g.index.min(), "2024-12-31")); m["gross_mean"] = g.mean(); m["net_20bp"] = (g - 0.002).mean(); m["net_ex_top3"] = net.drop(net.nlargest(3).index).mean()
    m["ci90"] = tuple(np.percentile([net.sample(len(net), replace=True, random_state=k).mean() for k in range(1000)], [5, 95]))
    log(f"H{i+1:02d}", "H", "V1.0-rule", f"V1.0 rule on {t} vs {'SPY' if t!='^RUT' else '^GSPC'}", {"inception-2024": m}, "REJECTED" if m["mean"] <= 0 else "INCONCLUSIVE")
    print(t, round(m["mean"] * 100, 3))
