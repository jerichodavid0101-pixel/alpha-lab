# E012: Post-earnings-announcement drift, survivorship-free   (hypothesis H015)
Registered: 2026-12-15T09:35Z, before any results were computed.

## Hypothesis and mechanism
Investors under-react to earnings news (limited attention, anchoring); prices keep drifting in the
direction of the announcement surprise for weeks. Surprise proxy: the market-adjusted announcement return
(EAR), which needs no analyst forecasts.

## Data
Announcement dates: SEC 8-K filings listing item 2.02 (Results of Operations), data.sec.gov submissions JSON,
acceptance time used to define day 0 (accepted after 16:00 ET -> next trading day). Firms: CIKs mapped to
tickers via the SEC insider dataset (includes delisted firms), restricted to names that were in the top-1000
dollar-volume panel at any month-end 2006-2022. Prices: EODHD daily adjusted, incl. delisted. SPY benchmark.
Period: announcements 2006-01 .. 2022-09 (60-day windows end before 2023).

## Rules
EAR = cumulative return days 0..+1 minus SPY over the same days. Each calendar quarter, rank announcements by
EAR using breakpoints from the PREVIOUS quarter's EAR distribution (no look-ahead). Long top decile,
short bottom decile. Entry at close of day +2, hold to close of day +62 (60 trading days). Abnormal return
= stock minus SPY over the hold.

## Variants (n_variants = 4)
- V1 (primary): deciles, hold 60 days, all eligible (close >= $5 at day +2, in top-1000 at previous month-end).
- V2: hold 20 days.  V3: top-500 names only.  V4: quintiles.

## Costs
10 bps per side per name (liquid names) -> 20 bps round trip per leg.

## Inference
Calendar-time: average net long-minus-short abnormal of events entering each month; NW t (3 lags).

## Rejection criteria (any one rejects H015)
1. V1 calendar-time net L/S mean NW t < 2.0.
2. 2013-2022 net mean <= 0 or t < 1.0.
3. Net mean L/S per event < 1.0% over 60 days.
4. Long leg alone (vs SPY) negative (short side might be uninvestable/borrow-constrained).
