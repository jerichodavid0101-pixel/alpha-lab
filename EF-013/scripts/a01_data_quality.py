"""EF-013-A01 data audit: calendar gaps, zero volume, OHLC sanity, open==prev close (stale opens), ex-div effects."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import pandas as pd, numpy as np
from ef import *
out = []
for t in ["IWM", "SPY"]:
    d = y(t); d = d[d.index >= "2000-05-26"]
    out.append(f"## {t} (Yahoo): {len(d)} rows {d.index.min().date()} – {d.index.max().date()}")
    bad = d[(d.high < d[["open", "close"]].max(axis=1) - 1e-6) | (d.low > d[["open", "close"]].min(axis=1) + 1e-6)]
    out.append(f"- OHLC inconsistent rows (open/close outside high-low): {len(bad)} {list(bad.index.date[:10])}")
    lowv = d[d.volume < d.volume.rolling(20).median() * 0.1]
    out.append(f"- Volume < 10% of 20d median: {len(lowv)} rows {[ (str(i.date()), int(v)) for i, v in lowv.volume.items()][:12]}")
    flat = d[(d.open == d.high) & (d.high == d.low) & (d.low == d.close)]
    out.append(f"- Flat bars (O=H=L=C): {len(flat)} {list(flat.index.date[:10])}")
    st = d[(d.open == d.close.shift())]
    out.append(f"- Open exactly equal to previous close: {len(st)} rows (by year: {st.index.year.value_counts().sort_index().to_dict()})")
    jumps = d[(d.close.pct_change().abs() > 0.12)]
    out.append(f"- |close-to-close| > 12%: {[(str(i.date()), round(v*100,2)) for i, v in d.close.pct_change()[jumps.index].items()]}")
# calendar consistency
a, b = y("IWM"), y("SPY"); a = a[a.index >= "2000-05-26"]; b = b[b.index >= "2000-05-26"]
out.append(f"## Calendar: IWM-only dates {sorted(set(a.index) - set(b.index))[:10]}, SPY-only dates {[str(x.date()) for x in sorted(set(b.index) - set(a.index))][:10]}")
bd = pd.bdate_range(a.index.min(), a.index.max()); miss = bd.difference(a.index)
out.append(f"- Weekdays without an IWM bar: {len(miss)} (holidays + closures; 2001-09-11..14, 2012-10-29/30 Sandy, 2018-12-05, 2025-01-09 should be among them): "
           f"{[str(x.date()) for x in miss if x.year in (2001, 2012, 2018, 2025)]}")
gaps = a.index.to_series().diff().dt.days; out.append(f"- Gaps > 4 calendar days: {[(str(i.date()), int(g)) for i, g in gaps[gaps > 4].items()]}")
# dividends: signals created purely by ex-dividend price drops
F = pd.read_parquet(RAW / "features_IWM_SPY.parquet")
dvI = pd.read_parquet(RAW / "massive_div_IWM.parquet"); dvS = pd.read_parquet(RAW / "massive_div_SPY.parquet")
exI = set(pd.to_datetime(dvI.ex_dividend_date)); exS = set(pd.to_datetime(dvS.ex_dividend_date))
raw_sig = F.rel <= -0.01; tr_sig = F.rel_tr <= -0.01
diff_on = F.index[raw_sig & ~tr_sig]; diff_off = F.index[~raw_sig & tr_sig]
out.append(f"## Raw vs dividend-adjusted signal: raw {int(raw_sig.sum())} signals, total-return {int(tr_sig.sum())}. "
           f"Raw-only: {len(diff_on)} (on IWM ex-date: {sum(d in exI for d in diff_on)}), adj-only: {len(diff_off)} (on SPY ex-date: {sum(d in exS for d in diff_off)}). Ex-dates known from 2003/2007 (Massive).")
out.append(f"- Raw-only dates: {[str(d.date()) for d in diff_on]}")
out.append(f"- Adj-only dates: {[str(d.date()) for d in diff_off]}")
open(ROOT / "results" / "A01_data_audit.md", "w").write("\n".join(out)); print("\n".join(out))
