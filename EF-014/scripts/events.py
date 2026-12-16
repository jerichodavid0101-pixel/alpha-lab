"""Point-in-time corporate-action and short-interest features on the (date x ticker) grid."""
import os
from pathlib import Path
import numpy as np, pandas as pd
RAW = Path(os.environ.get("EF014_RAW", Path(__file__).resolve().parents[1] / "data" / "raw"))
SI_LAG_BDAYS = 8  # FINRA short interest is published ~7 business days after settlement
def _grid(idx, cols, df, datecol, valcol=None):
    g = pd.DataFrame(np.nan if valcol else False, index=idx, columns=cols)
    df = df[df.ticker.isin(cols)].copy(); df["d"] = pd.to_datetime(df[datecol])
    pos = idx.searchsorted(df["d"])  # first trading day on/after the known date
    df = df[pos < len(idx)]; pos = pos[pos < len(idx)]
    df["d2"] = idx[pos]
    if valcol is None:
        for d, t in zip(df.d2, df.ticker): g.at[d, t] = True
        return g.astype(bool)
    p = df.drop_duplicates(["d2", "ticker"], keep="last").pivot(index="d2", columns="ticker", values=valcol)
    return p.reindex(index=idx, columns=cols)
def add(F):
    idx, cols = F["c"].index, F["c"].columns
    # short interest
    si = pd.read_parquet(RAW / "short_interest.parquet")
    si["settlement_date"] = pd.to_datetime(si.settlement_date); si = si.sort_values(["ticker", "settlement_date"])
    si["si_chg"] = si.groupby("ticker").short_interest.pct_change(fill_method=None)
    si["known"] = si.settlement_date + pd.offsets.BDay(SI_LAG_BDAYS)
    F["dtc"] = _grid(idx, cols, si, "known", "days_to_cover").ffill(limit=25)
    F["si_chg"] = _grid(idx, cols, si, "known", "si_chg").ffill(limit=25)
    # dividends (known on declaration date; if the vendor has no declaration date the record is not used for
    # announcement events, only for the 'pays_div' status from its ex-date)
    dv = pd.read_parquet(RAW / "dividends.parquet"); dv = dv[dv.ticker.isin(cols)].copy()
    dv["ex"] = pd.to_datetime(dv.ex_dividend_date); dv = dv.sort_values(["ticker", "ex"])
    reg = dv[dv.dividend_type == "CD"].copy()
    reg["prev"] = reg.groupby("ticker").cash_amount.shift(1); reg["prevfreq"] = reg.groupby("ticker").frequency.shift(1)
    reg["n_prior"] = reg.groupby("ticker").cumcount()
    has_decl = "declaration_date" in reg and True
    ann = reg[reg.declaration_date.notna()] if has_decl else reg.iloc[0:0]
    same = ann.frequency == ann.prevfreq
    F["div_hike"] = _grid(idx, cols, ann[same & (ann.cash_amount >= 1.15 * ann.prev)], "declaration_date")
    F["div_cut"] = _grid(idx, cols, ann[same & (ann.cash_amount <= 0.75 * ann.prev)], "declaration_date")
    first = ann[ann.n_prior == 0]
    init = _grid(idx, cols, first, "declaration_date")
    F["div_init"] = init & (F["hist"] >= 500)  # ticker traded >=2y in our data with no earlier regular dividend
    sc = dv[(dv.dividend_type == "SC") & dv.declaration_date.notna()] if has_decl else dv.iloc[0:0]
    F["div_special"] = _grid(idx, cols, sc, "declaration_date")
    paid = _grid(idx, cols, reg, "ex")
    F["pays_div"] = paid.astype(float).rolling(400, min_periods=1).max().astype(bool)
    sp = pd.read_parquet(RAW / "splits.parquet")
    rs = _grid(idx, cols, sp[sp.split_from > sp.split_to], "execution_date"); fs = _grid(idx, cols, sp[sp.split_to > sp.split_from], "execution_date")
    F["rsplit5"] = rs.astype(float).rolling(5, min_periods=1).max().astype(bool)
    F["fsplit3"] = fs.astype(float).rolling(3, min_periods=1).max().astype(bool)
    return F
