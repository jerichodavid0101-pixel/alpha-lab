# E051: Earnings release timing and post-announcement drift   (hypothesis H052)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Investor attention is lower for earnings that arrive after the close: the news is digested overnight by fewer
participants, so the initial reaction is less complete and drift should be larger than for releases made before
the close. E012 found no PEAD overall (t 0.48); this tests whether it hides in after-close releases.

## Data
data/panels/earnings_8k202.parquet (8-K item 2.02 filings with SEC acceptance timestamps), 2006-01 to 2022-09,
point-in-time top-1,000 dollar-volume names, EODHD daily adjusted prices (cached), SPY. Identical event set and
return windows to E012. Timing proxy = 8-K acceptance time in New York time (the press release is usually a few
minutes earlier; stated limitation).
- Group A "after close": acceptance at or after 16:00 ET (day 0 = next trading day).
- Group B "before close": acceptance before 16:00 ET (day 0 = same day; mostly pre-market releases).

## Strategy (E012 machinery, run separately in each group)
EAR = return days 0..+1 minus SPY. Each quarter, deciles by EAR using the previous quarter's breakpoints within
the same group. Long top / short bottom decile, enter close of day +2, hold 60 trading days, 20 bp round trip
per leg. Calendar-time monthly L/S, NW t (3 lags).
- V1 (primary): group A L/S.
- V2: A minus B L/S difference (months where both exist), NW t.
- V3: group A, 20-day hold.
- V4: group B only (for reference).
n_variants = 4.

## Rejection criteria (any one rejects H052)
1. V1 net L/S NW t < 2.0.
2. V1 2013-2022 net mean <= 0.
3. V2 difference NW t < 1.5.
4. Fewer than 2,000 group-A events in portfolios.
