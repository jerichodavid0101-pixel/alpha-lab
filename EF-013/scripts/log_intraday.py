"""Log E01 intraday variants (2017-2026, descriptive) into the ledger."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
X = pd.read_csv(ROOT / "results" / "E01_intraday_trades.csv", index_col=0, parse_dates=True)
V = {"E03 entry 09:35->close": X["r_09:34_to_close"], "E04 entry 09:45->close": X["r_09:44_to_close"], "E05 entry 10:00->close": X["r_09:59_to_close"],
     "E06 entry 10:30->close": X["r_10:29_to_close"], "E07 entry 12:00->close": X["r_11:59_to_close"], "E08 entry 15:00->close": X["r_14:59_to_close"],
     "E09 stabilisation entry 10:00": X.stab_entry, "F01 open->09:45 (15m hold)": X["r_open_to_09:44"], "F02 open->10:00 (30m)": X["r_open_to_09:59"],
     "F04 open->10:30 (1h)": X["r_open_to_10:29"], "F06 open->12:00": X["r_open_to_11:59"]}
for k, s in V.items():
    s = s.dropna(); net = s - 0.001; m = metrics(net, years_between("2017-01-01", "2026-12-14")); m["gross_mean"] = s.mean()
    m["ci90"] = tuple(np.percentile([net.sample(len(net), replace=True, random_state=i).mean() for i in range(2000)], [5, 95]))
    m["net_20bp"] = (s - 0.002).mean(); m["net_ex_top3"] = net.drop(net.nlargest(3).index).mean()
    log(k.split()[0], k[0], "intraday-desc", k[4:], {"2017-2026": m}, "REJECTED" if m["mean"] <= 0 else "INCONCLUSIVE")
    print(k, f"{m['mean']*100:+.3f}% t {m['t']:.2f}")
