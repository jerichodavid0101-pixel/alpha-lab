"""EF-014 batch v2: point-in-time SEC features on the (date x ticker) grid.

Known date = FILING_DATE (insider Forms 4/5) / `filed` (XBRL 10-Q/10-K) / EDGAR index date (NT 10-K, NT 10-Q).
A filing is mapped to the first trading day ON OR AFTER its known date (the signal fires after that day's close).
Only data known by day t is used for features at t.

Plainest-reading choices (documented here, see also hypotheses_v2.py):
- Insider rows: non-derivative transactions in DOCUMENT_TYPE 4 or 5 (amendments 4/A, 5/A excluded to avoid
  double counting). Purchase = TRANS_CODE 'P' and TRANS_ACQUIRED_DISP_CD 'A'; sale = 'S' and 'D'; value = shares x price.
- An insider = a reporting owner CIK. Transactions are attached to a filing (accession); every reporting owner on a
  joint filing is credited with that filing's value. Dollar totals over several insiders count each accession once.
- Ticker = upper-cased ISSUERTRADINGSYMBOL; kept only if it is a column of the price panel and, when the Massive ticker
  reference gives CIKs for that symbol, ISSUERCIK is one of them.
- XBRL / NT filings carry only a CIK: mapped to every panel ticker whose Massive reference CIK matches and that has a
  valid bar on the mapped day (share classes such as GOOG/GOOGL both get the event).
- Revenue tag priority: Revenues, RevenueFromContractWithCustomerExcludingAssessedTax,
  RevenueFromContractWithCustomerIncludingAssessedTax, SalesRevenueNet (first tag with both values present).
  YoY growth is measured inside the filing: current period (qtrs 1 for 10-Q, 4 for 10-K) vs the same-length period
  ending 350-380 days earlier. "Prior filing's YoY" = the YoY of the company's previous 10-Q/10-K.
- Quarterly net income (NetIncomeLoss, else ProfitLoss): qtrs=1 values from all filings known so far (latest filed
  value per quarter-end); a 10-K's Q4 = FY (qtrs 4) minus nine-month (qtrs 3) value for the same fiscal year.
- Shares outstanding = dei EntityCommonStockSharesOutstanding (non-segmented row if present, else the sum of class rows)
  at the filing's cover date; the FSDS num file almost never carries dei values (114 rows in 2017-2026), so where it
  is missing the balance-sheet us-gaap CommonStockSharesOutstanding at the period date is used (data-forced substitute); "~1y earlier" = the company's filing filed 300-430 days before, closest to 365 days.
- Forms used for XBRL features: 10-Q and 10-K (amendments and 10-KT excluded)."""
import os, io, glob, zipfile
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; RAW = Path(os.environ.get("EF014_RAW", ROOT / "data" / "raw")); SEC = RAW / "sec"
REV_TAGS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"]
NI_TAGS = ["NetIncomeLoss", "ProfitLoss"]; SH_TAG = "EntityCommonStockSharesOutstanding"; SH_TAG2 = "CommonStockSharesOutstanding"
KEEP_TAGS = set(REV_TAGS + NI_TAGS + [SH_TAG, SH_TAG2])
OFFICER_PAT = r"CEO|CFO|CHIEF EXECUTIVE|CHIEF FINANCIAL"

# ---------------------------------------------------------------- parsing of the bulk quarterly data sets
def _tsv(z, name, cols):
    with z.open(name) as f: return pd.read_csv(f, sep="\t", usecols=cols, dtype=str, quoting=3, on_bad_lines="skip")
def parse_insider_zip(p):
    z = zipfile.ZipFile(p)
    sub = _tsv(z, "SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERTRADINGSYMBOL"])
    tr = _tsv(z, "NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_CODE", "TRANS_SHARES", "TRANS_PRICEPERSHARE", "TRANS_ACQUIRED_DISP_CD"])
    own = _tsv(z, "REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP", "RPTOWNER_TITLE"])
    return sub, tr, own
def insider_table():
    """One row per (accession, owner) with the accession's open-market purchase and sale values."""
    cache = SEC / "insider_acc.parquet"
    zips = sorted(SEC.glob("insider_*q*.zip"))
    if cache.exists() and cache.stat().st_mtime > max(z.stat().st_mtime for z in zips): return pd.read_parquet(cache)
    out = []
    for p in zips:
        sub, tr, own = parse_insider_zip(p); out.append(_acc_rows(sub, tr, own, "%d-%b-%Y"))
    A = pd.concat(out, ignore_index=True).drop_duplicates(["acc", "owner"]); A.to_parquet(cache); return A
def _acc_rows(sub, tr, own, datefmt):
    sub = sub[sub.DOCUMENT_TYPE.isin(["4", "5"])].copy()
    tr = tr[tr.ACCESSION_NUMBER.isin(sub.ACCESSION_NUMBER)].copy()
    tr["val"] = pd.to_numeric(tr.TRANS_SHARES, errors="coerce") * pd.to_numeric(tr.TRANS_PRICEPERSHARE, errors="coerce")
    buy = (tr.TRANS_CODE == "P") & (tr.TRANS_ACQUIRED_DISP_CD == "A"); sell = (tr.TRANS_CODE == "S") & (tr.TRANS_ACQUIRED_DISP_CD == "D")
    tr["buy"] = tr.val.where(buy, 0).fillna(0); tr["sell"] = tr.val.where(sell, 0).fillna(0)
    tr["nbuy"] = buy.astype(int)
    g = tr.groupby("ACCESSION_NUMBER")[["buy", "sell", "nbuy"]].sum()
    g = g[(g.nbuy > 0) | (g.sell > 0)]
    s = sub.set_index("ACCESSION_NUMBER").loc[sub.ACCESSION_NUMBER.isin(g.index).to_numpy()]
    s = s[~s.index.duplicated()]
    g = g.join(s, how="inner")
    o = own[own.ACCESSION_NUMBER.isin(g.index)].copy()
    o["officer"] = o.RPTOWNER_TITLE.fillna("").str.upper().str.contains(OFFICER_PAT, regex=True)
    df = o.merge(g, left_on="ACCESSION_NUMBER", right_index=True)
    return pd.DataFrame(dict(acc=df.ACCESSION_NUMBER, filed=pd.to_datetime(df.FILING_DATE, format=datefmt, errors="coerce"),
                             issuer_cik=pd.to_numeric(df.ISSUERCIK, errors="coerce"), symbol=df.ISSUERTRADINGSYMBOL.fillna("").str.strip().str.upper(),
                             owner=pd.to_numeric(df.RPTOWNERCIK, errors="coerce"), officer=df.officer, buy=df.buy, sell=df.sell, nbuy=df.nbuy))
def fsds_tables():
    """sub (10-Q/10-K filings) and the facts needed (revenue, net income, dei shares) from the XBRL data sets."""
    cs, cf = SEC / "fsds_sub.parquet", SEC / "fsds_facts.parquet"
    zips = sorted(SEC.glob("fsds_*q*.zip"))
    if cs.exists() and cs.stat().st_mtime > max(z.stat().st_mtime for z in zips): return pd.read_parquet(cs), pd.read_parquet(cf)
    S, N = [], []
    for p in zips:
        z = zipfile.ZipFile(p)
        s = _tsv(z, "sub.txt", ["adsh", "cik", "form", "period", "filed"]); s = s[s.form.isin(["10-Q", "10-K"])]
        with z.open("num.txt") as f:
            for ch in pd.read_csv(f, sep="\t", dtype=str, quoting=3, on_bad_lines="skip", chunksize=2_000_000,
                                  usecols=lambda c: c in ("adsh", "tag", "ddate", "qtrs", "uom", "segments", "coreg", "value")):
                ch = ch[ch.tag.isin(KEEP_TAGS) & ch.adsh.isin(s.adsh) & ch.coreg.isna()]
                if "segments" not in ch: ch["segments"] = np.nan
                N.append(ch[["adsh", "tag", "ddate", "qtrs", "uom", "segments", "value"]])
        S.append(s); print("fsds parsed", p.name, flush=True)
    sub = pd.concat(S).drop_duplicates("adsh"); sub["cik"] = sub.cik.astype(int)
    sub["filed"] = pd.to_datetime(sub.filed, format="%Y%m%d"); sub["period"] = pd.to_datetime(sub.period, format="%Y%m%d")
    fa = pd.concat(N).drop_duplicates(); fa["ddate"] = pd.to_datetime(fa.ddate, format="%Y%m%d", errors="coerce")
    fa["qtrs"] = pd.to_numeric(fa.qtrs, errors="coerce"); fa["value"] = pd.to_numeric(fa.value, errors="coerce")
    fa["seg"] = fa.segments.notna() & (fa.segments.astype(str).str.len() > 0); fa = fa.drop(columns="segments")
    sub.to_parquet(cs); fa.to_parquet(cf); return sub, fa
def nt_table():
    rows = []
    for p in sorted(SEC.glob("ntidx_*.tsv")):
        for l in open(p):
            if not l.strip(): continue
            form = "NT 10-K" if l.startswith("NT 10-K") else "NT 10-Q"
            parts = l[len(form):].split()
            # ... company name ... CIK date filename : CIK, date, file are the last three tokens
            rows.append(dict(form=form, cik=int(parts[-3]), filed=pd.Timestamp(parts[-2]), file=parts[-1]))
    for p in sorted(SEC.glob("daily_nt_*.tsv")):
        rows += pd.read_csv(p, sep="\t", parse_dates=["filed"]).to_dict("records")
    return pd.DataFrame(rows).drop_duplicates("file") if rows else pd.DataFrame(columns=["form", "cik", "filed", "file"])

# ---------------------------------------------------------------- filing-level XBRL metrics (shared by backtest and daily run)
def filing_metrics(sub, fa):
    """Per 10-Q/10-K filing: yoy revenue growth, prior filing's yoy, profit turn flag, shares growth vs ~1y earlier."""
    sub = sub.sort_values(["cik", "filed", "adsh"]).reset_index(drop=True)
    f = fa[~fa.seg & fa.value.notna()]
    rev = f[f.tag.isin(REV_TAGS) & (f.uom == "USD")].merge(sub[["adsh", "form", "period"]], on="adsh")
    rev["Q"] = np.where(rev.form == "10-Q", 1, 4); rev = rev[rev.qtrs == rev.Q]
    lag = (rev.period - rev.ddate).dt.days
    cur = rev[lag == 0]; pri = rev[(lag >= 350) & (lag <= 380)]
    m = cur.merge(pri[["adsh", "tag", "value"]], on=["adsh", "tag"], suffixes=("", "_p")).drop_duplicates(["adsh", "tag"])
    m = m[m.value_p > 0]; m["yoy"] = m.value / m.value_p - 1
    m["pri"] = m.tag.map({t: i for i, t in enumerate(REV_TAGS)}); m = m.sort_values("pri").drop_duplicates("adsh")
    sub = sub.merge(m[["adsh", "yoy"]], on="adsh", how="left")
    sub["yoy_prev"] = sub.groupby("cik").yoy.shift(1)
    sub["rev_accel"] = (sub.yoy >= 0.30) & (sub.yoy > sub.yoy_prev)
    # quarterly net income history
    ni = f[f.tag.isin(NI_TAGS) & (f.uom == "USD")].merge(sub[["adsh", "cik", "form", "period", "filed"]], on="adsh")
    ni["pri"] = ni.tag.map({t: i for i, t in enumerate(NI_TAGS)})
    ni = ni.sort_values("pri").drop_duplicates(["adsh", "ddate", "qtrs"])
    q1 = ni[ni.qtrs == 1][["cik", "filed", "adsh", "ddate", "value"]]
    fy = ni[(ni.qtrs == 4) & (ni.form == "10-K") & (ni.ddate == ni.period)][["cik", "filed", "adsh", "ddate", "value"]]
    m9 = ni[ni.qtrs == 3][["cik", "filed", "ddate", "value"]]
    j = fy.merge(m9, on="cik", suffixes=("", "_9"))
    j = j[(j.filed_9 <= j.filed) & (j.ddate - j.ddate_9).dt.days.between(80, 100)].sort_values("filed_9").drop_duplicates("adsh", keep="last")
    q4 = j.assign(value=j.value - j.value_9)[["cik", "filed", "adsh", "ddate", "value"]]
    Q = pd.concat([q1, q4], ignore_index=True)
    turn = {}
    for cik, g in Q.groupby("cik"):
        g = g.sort_values("filed")
        for s in sub[sub.cik == cik].itertuples():
            known = g[g.filed <= s.filed].sort_values("filed").drop_duplicates("ddate", keep="last").set_index("ddate").value
            if s.period not in known.index: continue
            prev = known[(known.index < s.period - pd.Timedelta(days=45)) & (known.index >= s.period - pd.Timedelta(days=400))].sort_index()
            turn[s.adsh] = bool(known[s.period] > 0 and len(prev) >= 4 and (prev.iloc[-4:] < 0).all())
    sub["profit_turn"] = sub.adsh.map(turn).fillna(False).astype(bool)
    # shares outstanding (dei)
    def _sh(tag, at_period):
        sh = fa[(fa.tag == tag) & fa.value.notna()].copy()
        if at_period: sh = sh.merge(sub[["adsh", "period"]], on="adsh"); sh = sh[sh.ddate == sh.period]
        sh = sh[sh.ddate == sh.groupby("adsh").ddate.transform("max")]
        ns = sh[~sh.seg].groupby("adsh").value.sum(); cl = sh[sh.seg].groupby("adsh").value.sum()
        return ns.combine_first(cl)
    # dei cover-page count where present; the FSDS num file rarely carries dei values (114 rows 2017-2026), so the
    # balance-sheet us-gaap CommonStockSharesOutstanding at the period date is used otherwise
    shares = _sh(SH_TAG, False).combine_first(_sh(SH_TAG2, True)); sub["shares"] = sub.adsh.map(shares)
    growth = {}
    for cik, g in sub[sub.shares > 0].groupby("cik"):
        fd = g.filed.to_numpy(); sv = g.shares.to_numpy()
        for i in range(len(g)):
            d = (fd[i] - fd).astype("timedelta64[D]").astype(int); ok = (d >= 300) & (d <= 430)
            if ok.any(): j = np.argmin(np.where(ok, np.abs(d - 365), 10**9)); growth[g.adsh.iloc[i]] = sv[i] / sv[j] - 1
    sub["sh_growth"] = sub.adsh.map(growth); sub["dilution"] = sub.sh_growth >= 0.20
    return sub

# ---------------------------------------------------------------- grid construction
def _cik_map():
    t = pd.read_parquet(RAW / "tickers.parquet"); t = t[t.cik.notna()].copy(); t["cik"] = pd.to_numeric(t.cik, errors="coerce")
    return t.dropna(subset=["cik"])[["ticker", "cik"]].drop_duplicates()
def _pos(idx, dates): p = idx.searchsorted(pd.to_datetime(dates)); return p
def _window_any(B, k):
    """B bool (T x N) -> True at t if any B in [t-k+1, t]."""
    c = np.cumsum(B.astype(np.int32), axis=0); out = c.copy(); out[k:] -= c[:-k]; return out > 0
def _window_sum(X, k):
    c = np.cumsum(X.astype(np.float64), axis=0); out = c.copy(); out[k:] -= c[:-k]; return out
def add(F, insider=None, fsub=None, nt=None):
    """Adds v2 SEC features to F. insider / fsub (output of filing_metrics) / nt may be passed (daily run);
    otherwise they are built from the bulk quarterly data sets."""
    idx, cols = F["c"].index, F["c"].columns; T, N = len(idx), len(cols); col = {c: i for i, c in enumerate(cols)}
    valid = F["valid_day"].to_numpy()
    cm = _cik_map(); ciks_of = cm.groupby("ticker").cik.apply(set).to_dict(); tick_of = cm[cm.ticker.isin(col)].groupby("cik").ticker.apply(list).to_dict()
    # ---- insider
    A = insider if insider is not None else insider_table()
    A = A[A.symbol.isin(col) & A.filed.notna()].copy()
    okc = [(s not in ciks_of) or (c in ciks_of[s]) for s, c in zip(A.symbol, A.issuer_cik)]; A = A[np.array(okc, bool)]
    A["p"] = _pos(idx, A.filed); A = A[A.p < T]; A["j"] = A.symbol.map(col)
    start = A.filed.min(); allbuys = A[A.nbuy > 0]
    A = A[A.filed >= idx[0]]  # filings before the panel start only count as history for H55
    buys = A[A.nbuy > 0]; sells = A[A.sell > 0]
    def grid_max(df, val):
        g = np.zeros((T, N), np.float32); d = df.groupby(["p", "j"])[val].max() if len(df) else pd.Series(dtype=float)
        if len(d): g[d.index.get_level_values(0), d.index.get_level_values(1)] = d.to_numpy()
        return g
    own_day = buys.groupby(["p", "j", "owner"]).buy.sum().reset_index()  # per insider per day (accessions summed)
    F["ins_buy_max_today"] = pd.DataFrame(grid_max(own_day, "buy"), idx, cols)
    off = buys[buys.officer].groupby(["p", "j", "owner"]).buy.sum().reset_index()
    F["ins_ceocfo_buy_today"] = pd.DataFrame(grid_max(off, "buy"), idx, cols)
    acc_day = buys.drop_duplicates("acc").groupby(["p", "j"]).buy.sum()
    V = np.zeros((T, N)); V[acc_day.index.get_level_values(0), acc_day.index.get_level_values(1)] = acc_day.to_numpy()
    F["ins_buy_val5"] = pd.DataFrame(_window_sum(V, 5).astype(np.float32), idx, cols)
    B = np.zeros((T, N), bool); B[buys.p.to_numpy(), buys.j.to_numpy()] = True
    F["ins_buy_today"] = pd.DataFrame(B, idx, cols); F["ins_buy_any10"] = pd.DataFrame(_window_any(B, 10), idx, cols)
    # distinct buyers in last 10 trading days
    def distinct_window(df, k, minval=None, val=None):
        e = df[["p", "j", "owner"] + ([val] if val else [])].copy()
        ex = pd.concat([e.assign(p=e.p + i) for i in range(k)]); ex = ex[ex.p < T]
        if val: ex = ex.groupby(["p", "j", "owner"])[val].sum().reset_index(); ex = ex[ex[val] >= minval]
        cnt = ex.drop_duplicates(["p", "j", "owner"]).groupby(["p", "j"]).size()
        g = np.zeros((T, N), np.int16); g[cnt.index.get_level_values(0), cnt.index.get_level_values(1)] = cnt.to_numpy(); return g
    F["ins_buyers10"] = pd.DataFrame(distinct_window(buys, 10), idx, cols)
    sd = sells.groupby(["p", "j", "owner"]).sell.sum().reset_index()
    F["ins_sellers250_10"] = pd.DataFrame(distinct_window(sd, 10, 250_000, "sell"), idx, cols)
    # first purchase by any insider of the issuer in >= 2 years (730 calendar days) of data
    fb = np.zeros((T, N), bool)
    bd = allbuys[["j", "filed", "p"]].sort_values(["j", "filed"])
    bd["prevf"] = bd.groupby("j").filed.shift(1); bd = bd[bd.filed >= idx[0]]
    # several filings mapped to the same day: the day is 'first' if the earliest filing that day has no buy in the prior 730 days
    first = bd[(bd.filed >= start + pd.Timedelta(days=730)) & (bd.prevf.isna() | ((bd.filed - bd.prevf).dt.days >= 730))]
    fb[first.p.to_numpy(), first.j.to_numpy()] = True
    F["ins_first_buy_2y"] = pd.DataFrame(fb, idx, cols)
    # ---- XBRL filings
    def cik_grid(df, flag, k):
        g = np.zeros((T, N), bool)
        d = df[df[flag]] if flag else df
        for cik, fdt in zip(d.cik, d.filed):
            p = idx.searchsorted(fdt)
            if p >= T or fdt < idx[0]: continue
            for tk in tick_of.get(cik, []):
                j = col[tk]
                if valid[p, j]: g[p, j] = True
        return pd.DataFrame(_window_any(g, k) if k > 1 else g, idx, cols)
    S = fsub if fsub is not None else filing_metrics(*fsds_tables())
    F["fs_rev_accel5"] = cik_grid(S, "rev_accel", 5); F["fs_profit_turn5"] = cik_grid(S, "profit_turn", 5); F["fs_dilution5"] = cik_grid(S, "dilution", 5)
    NT = nt if nt is not None else nt_table()
    F["nt_today"] = cik_grid(NT, None, 1)
    return F
