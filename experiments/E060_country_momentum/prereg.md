# E060: Country ETF cross-sectional momentum   (hypothesis H065)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
News about a country's economy reaches prices slowly; country equity indices that outperformed over the past
year keep outperforming for a few months (Richards 1997; Asness, Moskowitz and Pedersen 2013).

## Data
Yahoo daily adjusted closes (full history; loader fixed 2026-12-16) for the 17 iShares country ETFs launched in
1996: EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWU EWW, plus EWT EWY EWZ (2000 launches) as
they appear. Month-end prices. Holdout 2023+ excluded. Each series' first date is printed and checked.

## Strategy and variants (n_variants = 4)
At month-end t, rank available ETFs by the return from t-12 to t-1 (skip the last month). Equal weight, hold one
month. Return in excess of the equal-weight average of all available ETFs (market-neutral). Cost 10 bp per side
on turnover, plus a 1%/yr borrow fee on the short leg.
- V1 (primary): long top 4, short bottom 4, 12-1 lookback.
- V2: 6-1 lookback.
- V3: long-only top 4 minus the equal-weight average (no short, no borrow).
- V4: 3-month lookback (t-3 to t).
NW t (6 lags). Months 1997-12 .. 2022-11.

## Rejection criteria (any one rejects H065)
1. V1 net mean NW t < 2.0.
2. V1 net mean <= 0 in 2010-2022.
3. V1 net Sharpe < 0.3.
4. Fewer than 10 ETFs available on average.
