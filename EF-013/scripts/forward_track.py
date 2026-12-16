"""EF-013 forward tracking (prospective paper log, no orders). Run after each US close.
Uses Massive daily bars (raw). Appends signals for V1.0 and C1 and fills outcomes of past signals.
Usage: python3 EF-013/scripts/forward_track.py"""
import os, sys, requests, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[1]; LOG = R / "forward_tracking" / "FORWARD_LOG.csv"; K = os.environ["MASSIVE_API_KEY"]
def day(t, a="2026-11-01", b=None):
    b = b or pd.Timestamp.now("UTC").strftime("%Y-%m-%d")
    j = requests.get(f"https://api.massive.com/v2/aggs/ticker/{t}/range/1/day/{a}/{b}", params={"adjusted": "true", "sort": "asc", "limit": 5000, "apiKey": K}, timeout=60).json()
    df = pd.DataFrame(j["results"]); df.index = (pd.to_datetime(df.t, unit="ms", utc=True) + pd.Timedelta(hours=12)).dt.tz_localize(None).dt.normalize()
    return df.rename(columns={"o": "open", "c": "close"})[["open", "close"]]
A, B = day("IWM"), day("SPY"); d = A.join(B, lsuffix="_a", rsuffix="_b").dropna()
d["ra"] = d.close_a.pct_change(); d["rb"] = d.close_b.pct_change(); d["rel"] = d.ra - d.rb
d["next_oc"] = (d.close_a / d.open_a - 1).shift(-1)
start = pd.Timestamp("2026-12-16")   # FWD partition start: signal dates on/after this
log = pd.read_csv(LOG, parse_dates=["signal_date"]) if LOG.exists() else pd.DataFrame(columns=["signal_date", "rule", "iwm_ret", "spy_ret", "rel", "next_oc", "net_10bp"])
rows = []
for dt, r in d[d.index >= start].iterrows():
    for rule, ok in [("V1.0", r.rel <= -0.01), ("C1", (r.rel <= -0.01) and (r.rb <= -0.01))]:
        if ok: rows.append(dict(signal_date=dt, rule=rule, iwm_ret=r.ra, spy_ret=r.rb, rel=r.rel, next_oc=r.next_oc, net_10bp=r.next_oc - 0.001 if pd.notna(r.next_oc) else None))
new = pd.DataFrame(rows, columns=log.columns)
out = pd.concat([log[~log.signal_date.isin(new.signal_date)], new]).sort_values(["signal_date", "rule"])
out.to_csv(LOG, index=False); print(f"last session {d.index.max().date()}: rel {d.rel.iloc[-1]*100:+.2f}%, SPY {d.rb.iloc[-1]*100:+.2f}% ; forward signals so far: {len(out)}")
print(out.tail(10).to_string(index=False))
