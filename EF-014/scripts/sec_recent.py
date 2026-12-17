"""Recent SEC data for the EF-014 daily run (batch v2). Fetches only what the v2 signals need for the latest days:
- EDGAR daily form indexes for the last 10 business days -> Form 4/5 filings (parsed from the filing text, same fields
  as the quarterly Insider Transactions Data Sets), NT 10-K/NT 10-Q notices, and 10-Q/10-K filers;
- XBRL instances (www.sec.gov Archives) of 10-Q/10-K filings of the last 5 business days, with history from the
  quarterly Financial Statement Data Sets of the last 2 years (data.sec.gov is not reachable from this network);
- the quarterly insider data sets of the last 3 years (history for H55), if not cached.
SEC_CONTACT_EMAIL must be set (declared User-Agent contact); without it, get() returns None and v2 is skipped.
Requests are rate-limited to ~8/s (SEC limit 10/s) and capped per run (EF014_SEC_MAX_REQ, default 18000, ~40 min cold; ~1,700 Form 4s per day once cached)."""
import os, re, time, json, zipfile
from pathlib import Path
import numpy as np, pandas as pd, requests
import sec_features as SF
SEC = SF.SEC; DAILY = SEC / "daily"; DAILY.mkdir(parents=True, exist_ok=True)
MAX_REQ = int(os.environ.get("EF014_SEC_MAX_REQ", "18000"))
class Client:
    def __init__(self, contact):
        self.s = requests.Session(); self.s.headers.update({"User-Agent": f"EF-014 research {contact}", "Accept-Encoding": "gzip, deflate"})
        self.n = 0; self.t = 0.0
    def get(self, url):
        if self.n >= MAX_REQ: raise RuntimeError("request cap")
        for i in range(4):
            dt = time.time() - self.t
            if dt < 0.125: time.sleep(0.125 - dt)
            self.t = time.time(); self.n += 1
            try:
                r = self.s.get(url, timeout=60)
                if r.status_code == 200: return r
                if r.status_code == 404: return None
            except requests.RequestException: pass
            time.sleep(2 * (i + 1))
        return None
def _idx_rows(c, d):
    f = DAILY / f"form_{d:%Y%m%d}.tsv"
    if f.exists(): return pd.read_csv(f, sep="\t", dtype=str)
    q = (d.month - 1) // 3 + 1
    r = c.get(f"https://www.sec.gov/Archives/edgar/daily-index/{d.year}/QTR{q}/form.{d:%Y%m%d}.idx")
    if r is None: return None  # holiday / not yet published
    rows = []
    for l in r.text.splitlines():
        m = re.match(r"^(4|5|NT 10-K|NT 10-Q|10-Q|10-K)\s{2,}(.*?)\s{2,}(\d+)\s+(\d{8})\s+(\S+)", l)
        if m: rows.append(dict(form=m.group(1), cik=m.group(3), filed=m.group(4), file=m.group(5)))
    df = pd.DataFrame(rows, columns=["form", "cik", "filed", "file"]).drop_duplicates("file")
    if d.normalize() < pd.Timestamp.now(tz="America/New_York").normalize().tz_localize(None): df.to_csv(f, sep="\t", index=False)
    return df
def _tag(x, name):
    m = re.search(rf"<{name}>\s*(?:<value>)?\s*([^<]*)", x); return m.group(1).strip() if m else ""
def parse_form4(txt, acc, filed):
    m = re.search(r"<ownershipDocument>.*?</ownershipDocument>", txt, re.S)
    if not m: return []
    x = m.group(0); issuer = re.search(r"<issuer>.*?</issuer>", x, re.S); iss = issuer.group(0) if issuer else ""
    sym = _tag(iss, "issuerTradingSymbol").upper(); icik = _tag(iss, "issuerCik")
    buy = sell = 0.0; nbuy = 0
    for t in re.findall(r"<nonDerivativeTransaction>.*?</nonDerivativeTransaction>", x, re.S):
        code = _tag(t, "transactionCode"); ad = _tag(t, "transactionAcquiredDisposedCode")
        try: v = float(_tag(t, "transactionShares")) * float(_tag(t, "transactionPricePerShare"))
        except ValueError: v = np.nan
        if code == "P" and ad == "A": buy += 0 if np.isnan(v) else v; nbuy += 1
        if code == "S" and ad == "D": sell += 0 if np.isnan(v) else v
    if nbuy == 0 and sell <= 0: return []
    out = []
    for o in re.findall(r"<reportingOwner>.*?</reportingOwner>", x, re.S):
        title = _tag(o, "officerTitle").upper()
        out.append(dict(acc=acc, filed=filed, issuer_cik=pd.to_numeric(icik, errors="coerce"), symbol=sym,
                        owner=pd.to_numeric(_tag(o, "rptOwnerCik"), errors="coerce"), officer=bool(re.search(SF.OFFICER_PAT, title)),
                        buy=buy, sell=sell, nbuy=nbuy))
    return out
def insider_day(c, d, rows):
    f = DAILY / f"ins_{d:%Y%m%d}.parquet"
    if f.exists(): return pd.read_parquet(f), True
    out, done = [], True
    for r in rows[rows.form.isin(["4", "5"])].itertuples():
        try: resp = c.get("https://www.sec.gov/Archives/" + r.file)
        except RuntimeError: done = False; break
        if resp is None: continue
        acc = r.file.rsplit("/", 1)[-1].replace(".txt", ""); out += parse_form4(resp.text, acc, pd.Timestamp(r.filed))
    df = pd.DataFrame(out, columns=["acc", "filed", "issuer_cik", "symbol", "owner", "officer", "buy", "sell", "nbuy"])
    if done and d.normalize() < pd.Timestamp.now(tz="America/New_York").normalize().tz_localize(None): df.to_parquet(f)
    return df, done
def xbrl_filing(c, cik, file, form, filed):
    """Facts (same columns as the FSDS extract) from one fresh 10-Q/10-K: EDGAR's XBRL instance in the filing folder
    (www.sec.gov Archives; data.sec.gov is not reachable from this network). Cached per accession."""
    acc = file.rsplit("/", 1)[-1].replace(".txt", ""); f = DAILY / "xbrl" / f"{acc}.parquet"; f.parent.mkdir(exist_ok=True)
    if f.exists(): return pd.read_parquet(f)
    base = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/"
    r = c.get(base + "index.json")
    if r is None: return None
    names = [x["name"] for x in r.json().get("directory", {}).get("item", [])]
    inst = [n for n in names if n.endswith("_htm.xml")] or [n for n in names if n.endswith(".xml") and not re.match(r"(FilingSummary|R\d+|MetaLinks)", n) and not re.search(r"_(cal|def|lab|pre)\.xml$", n)]
    if not inst: return None
    x = c.get(base + inst[0])
    if x is None: return None
    import xml.etree.ElementTree as ET
    try: root = ET.fromstring(x.content)
    except ET.ParseError: return None
    loc = lambda t: t.rsplit("}", 1)[-1]
    ctx = {}
    for cx in root.iter():
        if loc(cx.tag) != "context": continue
        st = en = inst_ = None; seg = False
        for e in cx.iter():
            n = loc(e.tag)
            if n == "startDate": st = e.text
            elif n == "endDate": en = e.text
            elif n == "instant": inst_ = e.text
            elif n in ("segment", "scenario"): seg = True
        ctx[cx.get("id")] = (st, en or inst_, seg)
    units = {}
    for u in root.iter():
        if loc(u.tag) == "unit":
            m = [e.text for e in u.iter() if loc(e.tag) == "measure"]
            units[u.get("id")] = "USD" if m == ["iso4217:USD"] else ("shares" if m == ["xbrli:shares"] else ",".join(m))
    rows, period = [], None
    for e in root:
        n = loc(e.tag)
        if n == "DocumentPeriodEndDate" and e.text: period = e.text.strip()
        if n not in SF.KEEP_TAGS or e.get("contextRef") not in ctx or e.text is None: continue
        st, en, seg = ctx[e.get("contextRef")]
        try: v = float(e.text)
        except ValueError: continue
        q = round((pd.Timestamp(en) - pd.Timestamp(st)).days / 91.3) if st else 0
        rows.append(dict(adsh=acc, tag=n, ddate=pd.Timestamp(en), qtrs=q, uom=units.get(e.get("unitRef"), ""), value=v, seg=seg))
    df = pd.DataFrame(rows, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "seg"]).drop_duplicates()
    durs = df[df.qtrs > 0].ddate
    try: per = pd.Timestamp(period) if period else (durs.max() if len(durs) else pd.NaT)
    except ValueError: per = durs.max() if len(durs) else pd.NaT
    df["cik"], df["form"], df["filed"], df["period"] = int(cik), form, pd.Timestamp(filed), per
    # FSDS rounds ddate and period to the nearest month end; do the same so fresh and historical filings compare
    rnd = lambda d: (d + pd.offsets.MonthEnd(0)) if d.day >= 15 else (d - pd.offsets.MonthEnd(1)) if d.day < 15 else d
    df["ddate"] = df.ddate.map(rnd); df["period"] = df.period.map(lambda d: rnd(d) if pd.notna(d) else d)
    df.to_parquet(f); return df
def ensure_quarterly_fsds(c, years=2):
    now = pd.Timestamp.now(); got = []
    for y in range(now.year - years, now.year + 1):
        for q in range(1, 5):
            out = SEC / f"fsds_{y}q{q}.zip"
            if out.exists() or pd.Timestamp(year=y, month=3 * q, day=1) + pd.offsets.MonthEnd(0) > now: continue
            r = c.get(f"https://www.sec.gov/files/dera/data/financial-statement-data-sets/{y}q{q}.zip")
            if r is not None: out.write_bytes(r.content); got.append(f"{y}q{q}")
    return got
def ensure_quarterly_insider(c, years=3):
    now = pd.Timestamp.now(); got = []
    for y in range(now.year - years, now.year + 1):
        for q in range(1, 5):
            out = SEC / f"insider_{y}q{q}.zip"
            if out.exists() or pd.Timestamp(year=y, month=3 * q, day=1) > now: continue
            r = c.get(f"https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip")
            if r is not None: out.write_bytes(r.content); got.append(f"{y}q{q}")
    return got
def get(asof, ndays=10):
    """Returns dict(insider, fsub, nt, notes, insider_days, quarterly_end) or None if SEC_CONTACT_EMAIL is missing."""
    contact = os.environ.get("SEC_CONTACT_EMAIL")
    if not contact: return None
    c = Client(contact); notes = []
    try: ensure_quarterly_insider(c)
    except RuntimeError: notes.append("request cap hit while fetching quarterly insider sets")
    Q = SF.insider_table() if list(SEC.glob("insider_*q*.zip")) else pd.DataFrame(columns=["acc", "filed", "issuer_cik", "symbol", "owner", "officer", "buy", "sell", "nbuy"])
    qend = Q.filed.max() if len(Q) else pd.NaT
    days = [d for d in pd.bdate_range(end=asof, periods=ndays)][::-1]  # newest first
    idx_rows, day_rows = [], {}
    for d in days:
        try: rows = _idx_rows(c, d)
        except RuntimeError: notes.append(f"request cap hit at index {d.date()}"); break
        if rows is not None: idx_rows.append(rows); day_rows[d] = rows
    R = pd.concat(idx_rows) if idx_rows else pd.DataFrame(columns=["form", "cik", "filed", "file"])
    R["filed"] = pd.to_datetime(R.filed, format="%Y%m%d"); R["cik"] = pd.to_numeric(R.cik)
    nt = SF.nt_table(); nt = pd.concat([nt, R[R.form.str.startswith("NT")][["form", "cik", "filed", "file"]]]).drop_duplicates("file")
    # XBRL: history from the quarterly Financial Statement Data Sets + fresh 10-Q/10-K filings of the last 5 business days
    try: ensure_quarterly_fsds(c)
    except RuntimeError: notes.append("request cap hit while fetching quarterly FSDS")
    hs, hf = SF.fsds_tables() if list(SEC.glob("fsds_*q*.zip")) else (pd.DataFrame(columns=["adsh", "cik", "form", "period", "filed"]), pd.DataFrame(columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "seg"]))
    recent = R[R.form.isin(["10-Q", "10-K"]) & (R.filed >= pd.bdate_range(end=asof, periods=5)[0])]
    fresh = []
    for r in recent.itertuples():
        try: df = xbrl_filing(c, r.cik, r.file, r.form, r.filed)
        except RuntimeError: notes.append("request cap hit during XBRL filings"); break
        except Exception: df = None
        if df is not None and len(df): fresh.append(df)
    if fresh:
        X = pd.concat(fresh, ignore_index=True)
        hs = pd.concat([hs, X.drop_duplicates("adsh")[["adsh", "cik", "form", "period", "filed"]]]).drop_duplicates("adsh", keep="last")
        hf = pd.concat([hf, X[["adsh", "tag", "ddate", "qtrs", "uom", "value", "seg"]]]).drop_duplicates()
    notes.append(f"fresh 10-Q/10-K XBRL parsed: {len(fresh)} of {len(recent)}")
    fsub = SF.filing_metrics(hs, hf) if len(hs) else pd.DataFrame(columns=["cik", "filed", "rev_accel", "profit_turn", "dilution"])
    ins, covered = [], []
    for d, rows in day_rows.items():
        if pd.notna(qend) and d <= qend: continue
        try: df, done = insider_day(c, d, rows)
        except RuntimeError: done = False; df = None
        if df is not None: ins.append(df)
        if done: covered.append(d)
        else: notes.append(f"Form 4 fetch incomplete for {d.date()} and earlier (request cap {MAX_REQ}); insider windows undercount"); break
    A = pd.concat([Q] + ins, ignore_index=True).drop_duplicates(["acc", "owner"]) if ins else Q
    covered = sorted(covered)
    gap = bool(pd.isna(qend) or not covered or pd.bdate_range(qend + pd.Timedelta(days=1), covered[0]).size > 1)
    if gap or pd.isna(qend): notes.append(f"insider history has a gap between the last quarterly SEC data set ({qend.date() if pd.notna(qend) else 'none'}) and the daily Form 4 cache ({covered[0].date() if covered else 'none'}): H55 (first buy in 2 years) skipped")
    notes.append(f"SEC requests this run: {c.n}")
    return dict(insider=A, fsub=fsub, nt=nt, notes=notes, insider_days=covered, quarterly_end=qend, h55_ok=not (gap or pd.isna(qend)))
