"""EF-014 hypothesis registry, batch v2 (H51-H62): SEC insider-trade and filing mosaics.
Implements HYPOTHESES_V2_SPEC.md (registered 2026-12-17 05:10 UTC) exactly; this file was committed before any v2
outcome was computed. Requires the SEC features from sec_features.add(F) on top of features.build + events.add.
All v1 rules apply: base universe (base() from hypotheses.py), entry next open, exit close of t+20, costs,
excess vs EW universe, de-dup, purge. Screening: DEV and VAL only (HOLD never used for v2).

Plainest-reading notes for ambiguous spec wording (feature definitions in sec_features.py):
- "filed today" = the filing's known date maps to day t (first trading day on/after the filing date).
- "in the last N trading days" = mapped day in [t-N+1, t].
- H51 / H56 "distinct insiders" = distinct reporting-owner CIKs. H56 "each selling >= $250k" = each insider's
  open-market sales summed over the 10-day window >= $250k.
- H52 "files a purchase >= $250k" = that officer's purchases filed that day summed (all their filings that day).
  Title match on RPTOWNER_TITLE (case-insensitive): CEO, CFO, CHIEF EXECUTIVE, CHIEF FINANCIAL.
- H53 / H62 "insider purchase >= $100k" = one insider's purchases filed that day summed >= $100k.
- H54 "volume >= 1.5x normal" = volume / prior 50-day median volume (v1 feature vz) >= 1.5;
  "within 5% of 52w low" = close <= 1.05 x 252-day minimum close (v1 feature lo252 <= 1.05).
- H55 "in >= 2 years of data" = no purchase filing by any insider of the issuer in the previous 730 calendar days,
  and the signal date is >= 730 days after the first filing in the insider data (2017-01-03) so fires from 2019-01.
- H56 RSI(2) = v1 feature rsi2. H57 "new 52w closing high" = v1 newhi252. H58 "gap today >= 0" = open_t / close_{t-1} - 1 >= 0.
- H59 shares outstanding up >= 20% vs the company's filing filed 300-430 days earlier (closest to 365 days).
- H60 NT notices come from the EDGAR form index (not in the XBRL data sets); forms 'NT 10-K' and 'NT 10-Q' exactly.
- H61 "pays a regular dividend" = v1 events feature pays_div (a regular cash dividend ex-date in the last 400 trading days).
- H62 the purchase must be filed on a trading day strictly after a gap day in [t-4, t] and on or before t.
"""
import numpy as np, pandas as pd
from hypotheses import base
H = []
def reg(i, name, fam, dirn, hz, why):
    def deco(fn): H.append(dict(id=f"H{i:02d}.v1", name=name, family=fam, dir=dirn, horizon=hz, rationale=why, fn=fn, batch="v2", needs_sec=True)); return fn
    return deco
@reg(51, "Insider cluster buy into weakness", "E insider", 1, 20, "Several insiders buying after a 15% fall: informed buyers disagree with the market")
def h51(F): return base(F) & (F["ins_buyers10"] >= 3) & (F["r60"] <= -0.15)
@reg(52, "CEO/CFO buys the dip", "E insider", 1, 20, "Top officers have the best information; a large personal purchase after a drop is a strong signal")
def h52(F): return base(F) & (F["ins_ceocfo_buy_today"] >= 250_000) & (F["r20"] <= -0.10)
@reg(53, "Insider buy vs crowded short", "E insider", 1, 20, "Insider buying against heavy short interest: one side is wrong, insiders know more; squeeze fuel")
def h53(F): return base(F) & (F["ins_buy_max_today"] >= 100_000) & (F["dtc"] >= 5)
@reg(54, "Insider buy at the 52w low", "E insider", 1, 20, "Insider buying at the yearly low on heavy volume: capitulation met by informed demand")
def h54(F): return base(F) & (F["ins_buy_val5"] >= 50_000) & (F["lo252"] <= 1.05) & (F["vz"] >= 1.5)
@reg(55, "First insider buy in 2 years", "E insider", 1, 20, "A break in a long silence of insider buying in an uptrend: new private information")
def h55(F): return base(F) & F["ins_first_buy_2y"] & (F["c"] > F["ma50"])
@reg(56, "Insider cluster selling into a spike", "E insider", -1, 20, "Several insiders selling size into a +40% run at extreme RSI: insiders see overvaluation")
def h56(F): return base(F) & (F["ins_sellers250_10"] >= 3) & (F["r60"] >= 0.40) & (F["rsi2"] > 90)
@reg(57, "Revenue acceleration breakout", "F filings", 1, 20, "Accelerating 30%+ revenue growth confirmed by price strength: under-reaction to fundamentals")
def h57(F): return base(F) & F["fs_rev_accel5"] & (F["newhi252"] | (F["r5"] >= 0.05))
@reg(58, "Profit turn", "F filings", 1, 20, "First profit after a year of losses, not sold on the day: inflection under-priced")
def h58(F): return base(F) & F["fs_profit_turn5"] & (F["gap"] >= 0)
@reg(59, "Dilution shock", "F filings", -1, 20, "Share count up 20%+ in a year in a downtrend: serial issuers keep underperforming")
def h59(F): return base(F) & F["fs_dilution5"] & (F["c"] < F["ma200"])
@reg(60, "Late filer", "F filings", -1, 20, "Notification of late filing signals accounting or liquidity trouble; negative drift")
def h60(F): return base(F) & F["nt_today"]
@reg(61, "Insider buy in an oversold dividend payer", "E insider", 1, 20, "Insiders buying a dividend payer after a 10% fall: signals the dividend is safe")
def h61(F): return base(F) & F["ins_buy_any10"] & F["pays_div"] & (F["r20"] <= -0.10)
@reg(62, "Insider buys after a crash gap", "E insider", 1, 20, "Insider buys right after a crash gap: the market over-reacted to the news")
def h62(F):
    gap = (F["gap"] <= -0.08).fillna(False).to_numpy(); big = (F["ins_buy_max_today"] >= 100_000).to_numpy()
    out = np.zeros_like(gap)
    for k in range(1, 5):  # gap at t-k (k=1..4, so the gap day is in [t-4, t]); purchase filed in (t-k, t]
        g = np.zeros_like(gap); g[k:] = gap[:-k]
        b = np.zeros_like(big)
        for i in range(0, k): b[i:] |= big[:len(big) - i] if i else big
        out |= g & b
    return base(F) & pd.DataFrame(out, index=F["c"].index, columns=F["c"].columns)
