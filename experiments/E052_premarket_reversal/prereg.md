# E052: Pre-market earnings reversal on a fresh cross-section   (hypothesis H059, post-hoc from E051)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
E051 found that earnings released before the close (80% pre-market) partly reverse over 60 days
(L/S -1.25%, t -1.78) in top-1,000 names. That pattern was found after looking, so it must be tested on data
not used in E051. Mechanism: pre-market news trades on thin early liquidity and overshoots.

## Fresh sample
Same 8-K 2.02 panel and windows, but only events where the firm ranked 1,001-2,000 by dollar volume at the
previous month-end (E051 used ranks 1-1,000, so no event overlaps). Limitation: the 8-K panel covers firms that
were top-1,000 at some month-end 2006-2022, so these are firms passing through the mid-cap band, not a full
random mid-cap sample. Prices EODHD daily (new fetches for missing tickers), SPY. 2006-01 to 2022-09.

## Strategy (E051 machinery)
Before-close releases (acceptance < 16:00 ET). EAR deciles with previous-quarter breakpoints. REVERSAL trade:
long bottom-EAR decile, short top-EAR decile, enter close of day +2, hold 60 days. Cost 40 bp round trip per leg
(smaller names). Calendar-time monthly, NW t (3 lags).
- V1 (primary): as above.
- V2: hold 20 days.
- V3: quintiles.
- V4: after-close releases with the same reversal trade (control: should be weaker than V1).
n_variants = 4.

## Rejection criteria (any one rejects H059)
1. V1 net reversal mean NW t < 2.0.
2. V1 2013-2022 net mean <= 0.
3. V1 minus V4 mean <= 0.
4. Fewer than 2,000 V1 events in portfolios.
