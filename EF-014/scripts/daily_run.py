"""EF-014 daily forward run (after the US close). 1) refresh recent data, 2) log today's signals for every
registered hypothesis version, 3) score matured forward signals, 4) write forward leaderboard + daily report.
Forward signals are logged BEFORE their outcomes exist; files in EF-014/forward/ are append-only.
Batch v2 (hypotheses_v2.py, SEC insider/filing signals) needs SEC_CONTACT_EMAIL: sec_recent.py then fetches only the
recent SEC data it needs (daily Form 4/5, NT notices, company facts of fresh 10-Q/10-K filers). If the variable is
missing (or --no-sec), v2 is skipped for that day with a note in the report.
Usage: python3 EF-014/scripts/daily_run.py [--no-fetch] [--no-sec] [--asof YYYY-MM-DD]"""
import os, sys, subprocess, importlib, glob, json
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; FWD = ROOT / "forward"; FWD.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
import panel as PA, features as FE, events as EV
from evaluate import Engine, nw_t, bh
from scipy import stats
WINDOW_BDAYS = 560
def registry():
    H = []
    for f in sorted(HERE.glob("hypotheses*.py")):
        m = importlib.import_module(f.stem); H += m.H
    return H
def main():
    args = sys.argv[1:]; today = pd.Timestamp.now(tz="America/New_York").normalize().tz_localize(None)
    asof = pd.Timestamp(args[args.index("--asof") + 1]) if "--asof" in args else today
    start = (asof - pd.offsets.BDay(WINDOW_BDAYS)).strftime("%Y-%m-%d")
    if "--no-fetch" not in args:
        env = dict(os.environ, EF014_REF_START="2016-01-01")
        subprocess.run([sys.executable, str(HERE / "fetch_panel.py"), start, asof.strftime("%Y-%m-%d"), "--ref"], check=True)
        subprocess.run([sys.executable, str(HERE / "fetch_ref.py"), (asof + pd.Timedelta(days=120)).strftime("%Y-%m-%d")], check=True, env=env)
    W = PA.load(start); W = {k: v.loc[:asof] for k, v in W.items()}
    F = FE.build(W); F = EV.add(F); E = Engine(F); last = F["c"].index[-1]
    H = registry(); reg = pd.read_csv(ROOT / "registry" / "STATUS.csv").set_index("id")
    skip, notes = set(), []
    sec = None
    if any(h.get("needs_sec") for h in H):
        import sec_recent as SR, sec_features as SF
        try: sec = None if "--no-sec" in args else SR.get(last)
        except Exception as e: notes.append(f"SEC fetch failed ({type(e).__name__}: {e}); v2 skipped today"); sec = None
        if sec is None:
            if not notes: notes.append("SEC_CONTACT_EMAIL not set (or --no-sec): batch v2 (H51-H62) skipped today")
            skip |= {h["id"] for h in H if h.get("needs_sec")}
        else:
            notes += sec["notes"]
            try:
                F = SF.add(F, insider=sec["insider"], fsub=sec["fsub"], nt=sec["nt"])
                if not sec["h55_ok"]: skip.add("H55.v1")
            except Exception as e:
                notes.append(f"SEC feature build failed ({type(e).__name__}: {e}); v2 skipped today"); skip |= {h["id"] for h in H if h.get("needs_sec")}
    # 1. log signals for the latest bar
    sig_f = FWD / "SIGNALS.csv"; S = pd.read_csv(sig_f, parse_dates=["date"]) if sig_f.exists() else pd.DataFrame()
    new = []
    if S.empty or last not in set(S.date):
        for h in H:
            st = reg.status.get(h["id"], "NEW")
            if st == "RETIRED" or h["id"] in skip: continue
            m = h["fn"](F).iloc[-1].fillna(False); tick = m[m].index.tolist()
            # same de-dup rule as the backtest: skip tickers already open in this hypothesis
            if not S.empty:
                prev = S[(S.hid == h["id"])]; pos = F["c"].index
                still_open = np.array([d in pos and pos.get_loc(d) > len(pos) - 1 - h["horizon"] for d in prev.date], dtype=bool)
                open_ = prev.loc[still_open, "ticker"]
                tick = [t for t in tick if t not in set(open_)]
            for t in tick:
                new.append(dict(date=last.date(), hid=h["id"], ticker=t, dir=h["dir"], horizon=h["horizon"], status_at_signal=st,
                                close=round(float(F["c"].at[last, t]), 4), adv20=round(float(F["adv20"].at[last, t])), logged_utc=pd.Timestamp.now("UTC").isoformat()))
        if new:
            S = pd.concat([S, pd.DataFrame(new)], ignore_index=True); S["date"] = pd.to_datetime(S.date)
        S.to_csv(sig_f, index=False, date_format="%Y-%m-%d")
    # 2. score matured signals (entry next open, exit close of t+H; excess vs base-universe EW, net of costs)
    from evaluate import cost_bp
    out = []; idx = F["c"].index
    for hz in sorted(S.horizon.unique()) if not S.empty else []:
        fr = E.fwd(int(hz)); bm = E.bench(int(hz)); sub = S[S.horizon == hz]
        for r in sub.itertuples():
            if r.date not in idx: continue
            i = idx.get_loc(r.date)
            if i + hz > len(idx) - 1 or r.ticker not in fr.columns: continue
            ret = fr.at[r.date, r.ticker]; b = bm.at[r.date]
            if pd.isna(ret): continue
            c = cost_bp(np.array([r.adv20]), np.array([r.close]), r.dir, hz)[0] / 1e4
            out.append(dict(date=r.date.date(), hid=r.hid, ticker=r.ticker, dir=r.dir, horizon=hz, exit_date=idx[i + hz].date(), ret=ret, bench=b,
                            net_x=r.dir * (ret - b) - c, net_raw=r.dir * ret - c))
    O = pd.DataFrame(out); O.to_csv(FWD / "OUTCOMES.csv", index=False)
    # 3. forward leaderboard
    rows = []
    for h in H:
        o = O[O.hid == h["id"]] if len(O) else O
        n = len(o); d = o.groupby("date").net_x.mean() if n else pd.Series(dtype=float)
        t = nw_t(d.to_numpy(), h["horizon"]) if len(d) >= 5 else np.nan
        p = 1 - stats.t.cdf(t, len(d) - 1) if np.isfinite(t) else np.nan
        ns = int((S.hid == h["id"]).sum()) if not S.empty else 0
        rows.append(dict(id=h["id"], name=h["name"], dir="long" if h["dir"] > 0 else "short", hold=h["horizon"], hist_status=reg.status.get(h["id"], "NEW"),
                         fwd_signals=ns, fwd_scored=n, fwd_mean_net_x=o.net_x.mean() if n else np.nan, fwd_win=(o.net_x > 0).mean() if n else np.nan, fwd_t=t, fwd_p=p))
    L = pd.DataFrame(rows); L["fwd_validated"] = (L.fwd_scored >= 60) & (L.fwd_mean_net_x > 0) & (L.fwd_p < 0.10)
    L.to_csv(FWD / "FORWARD_LEADERBOARD.csv", index=False)
    # 4. daily report
    td = [x for x in new]; nd = pd.DataFrame(td)
    lines = [f"# EF-014 daily report for {last.date()} (run {pd.Timestamp.now(tz='America/Toronto'):%Y-%m-%d %H:%M} Toronto)", "",
             f"Latest bar in data: {last.date()}" + ("" if last.normalize() == asof.normalize() else f" (no bar for {asof.date()}: holiday or data not yet published)"),
             f"New signals logged: {len(nd)} across {nd.hid.nunique() if len(nd) else 0} hypotheses. Entry = next open, paper only.", ""]
    if notes: lines += ["Notes:"] + [f"- {n}" for n in notes] + [""]
    if len(nd):
        lines += ["| Hyp | Status | Dir | Hold | Tickers |", "|---|---|---|---|---|"]
        for hid, g in nd.groupby("hid"):
            lines.append(f"| {hid} | {g.status_at_signal.iloc[0]} | {'long' if g.dir.iloc[0] > 0 else 'short'} | {g.horizon.iloc[0]}d | {', '.join(g.ticker.head(15))}{' ...' if len(g) > 15 else ''} |")
    lines += ["", f"Scored forward trades to date: {len(O)}", ""]
    top = L[L.fwd_scored > 0].sort_values("fwd_t", ascending=False)
    if len(top):
        lines += ["| Hyp | Hist status | Fwd scored | Mean net excess | Win | t |", "|---|---|---|---|---|---|"]
        for r in top.head(15).itertuples():
            lines.append(f"| {r.id} | {r.hist_status} | {r.fwd_scored} | {r.fwd_mean_net_x*100:.2f}% | {r.fwd_win*100:.0f}% | {r.fwd_t:.2f} |")
    (FWD / "reports").mkdir(exist_ok=True); (FWD / "reports" / f"{last.date()}.md").write_text("\n".join(lines) + "\n")
    (FWD / "LATEST_REPORT.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
if __name__ == "__main__": main()
