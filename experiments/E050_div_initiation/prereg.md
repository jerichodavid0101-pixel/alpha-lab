# E050: Dividend initiations drift   (hypothesis H053)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
A first dividend is a costly, sticky signal of durable cash flows. Michaely, Thaler and Womack (1995) found
prices keep drifting up for a year after initiations. Test whether that drift exists in liquid US stocks
2006-2022 and survives costs, trading only after the ex-date (so the event is public).

## Data
Cached EODHD daily EOD (raw close + adjusted close, delisted included) for the 1,936 tickers fetched in E045,
SPY from Yahoo. Holdout 2023+ excluded. Ex-dates inferred from drops in adjclose/close (method validated against
EODHD dividends in E019, 100% match). A drop between 0.01% and 15% is a dividend; larger moves are splits or
errors and are ignored.
Point-in-time filter: at the month-end before the ex-date the stock must be in the top 1,000 by dollar volume
with price >= $5 (EODHD monthly panel), which removes the "ever large" selection of the ticker list.

## Event definition
Initiation = an inferred ex-date with at least 3 years (756 trading days) of prior price history and no
inferred ex-date in those 3 years. Events 2006-01 to 2021-12 (so 12-month windows end before the holdout).

## Strategy and variants (n_variants = 4)
Buy at the close of ex-date + 1, equal-weight calendar-time portfolio, daily returns minus SPY, 20 bp round-trip
cost charged at entry. Monthly compounded excess returns, NW t (3 lags).
- V1 (primary): hold 12 months (252 trading days).
- V2: hold 6 months.
- V3: hold 3 months.
- V4: V1 but excess over the equal-weight average of all point-in-time-eligible stocks in the ticker list
  (controls for the equal-weight / mid-cap tilt vs SPY).

## Rejection criteria (any one rejects H053)
1. V1 net monthly excess NW t < 2.0.
2. V1 net mean <= 0 in months 2013-2022.
3. V4 NW t < 1.5.
4. Fewer than 100 events.
