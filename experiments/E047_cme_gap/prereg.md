# E047: Bitcoin "CME gap" fill   (hypothesis H049)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
CME bitcoin futures stop trading from Friday 16:00 to Sunday 17:00 Chicago time while spot trades all weekend.
Trader folklore says the resulting "gap" between the Friday CME close and the Sunday reopen "gets filled": price
returns toward the Friday close during the week. A real effect would need weekend spot moves to be partly noise
that institutional (CME-hours) flow reverses. Test: fade the weekend move from the Sunday reopen.

## Data
Binance BTCUSDT spot 1h klines (data.binance.vision), 2018-01 to 2022-12 (CME BTC futures listed Dec 2017).
Holdout 2023+ not downloaded. Times converted with America/Chicago (DST aware).
- Friday close price P_F = close of the spot 1h bar ending at Friday 16:00 CT.
- Sunday reopen price P_S = open of the spot 1h bar starting at Sunday 17:00 CT.
- gap g = P_S / P_F - 1. CME holiday closures are ignored (spot is used throughout; noted as a limitation).
Spot is used as the CME proxy because CME futures carry a basis; the gap in spot is the weekend move itself.

## Strategy and variants (n_variants = 4)
- V1 (primary): if |g| >= 1%, at P_S take position -sign(g) in spot BTC (short via perp/borrow assumed),
  hold to the next Friday 16:00 CT close. Return = -sign(g) * (P_F_next / P_S - 1) - 20 bp round trip.
- V2: all weeks, regression of the reopen-to-Friday return on g (slope < 0 expected).
- V3: as V1 but hold 24 hours only.
- V4: fill test. Share of V1 weeks in which price touches P_F before the next Friday close, vs a null: the
  same share for matched pseudo-gaps (same size, same direction) measured from Wednesday 17:00 CT over a
  3-day window back to the Monday-16:00 price ... simplified null: touch rate of a level at distance |g| from
  the entry price on the opposite side, measured from Sunday reopen in weeks with |g| < 0.5% (no real gap).
NW t-stats with 4 lags; weekly observations.

## Rejection criteria (any one rejects H049)
1. V1 net mean NW t < 2.0.
2. V1 net mean <= 0 in either 2018-2020 or 2021-2022.
3. Fewer than 50 V1 trades.
4. V2 slope t > -2.0 (no reversal relation across all weeks).
V4 is descriptive: fill rates far above the null support the folklore, but trading value is judged by V1.
