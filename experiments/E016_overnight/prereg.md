# E016: Overnight vs intraday returns   (hypothesis H003)
Registered: 2026-12-15T13:15Z, before any results were computed.

## Hypothesis and mechanism
Equity returns accrue mostly overnight (close-to-open), not intraday: compensation for bearing overnight
gap risk when liquidity is thin, and clientele effects (retail opening buying vs institutional intraday
selling). If so, holding only overnight via market-on-close / market-on-open auctions captures most of the
premium with less exposure.

## Data
Yahoo open/close/adjclose 1993 .. 2022: SPY (primary), QQQ, IWM, EFA. Open prices are adjusted with the
day's adjclose/close factor. T-bills (FRED DTB3) for the cash days/hours comparison.

## Rules
Overnight return_t = adjOpen_t / adjClose_{t-1} - 1; intraday = adjClose_t / adjOpen_t - 1.
## Variants (n_variants = 4)
- V1 (primary): long every night (buy MOC, sell MOO).
- V2: long only on weekday nights (Mon-Thu closes), flat over weekends.
- V3: long intraday only (MOO -> MOC), for contrast.
- V4: long overnight only after a down day (close-to-close < 0).
## Costs
1 bp per side (auction fees ~0.1 bp + impact), 2 bp per round trip each day; stress 2 bp per side.

## Rejection criteria (any one rejects H003)
1. SPY V1 net Sharpe < buy-and-hold Sharpe + 0.2.
2. SPY V1 2013-2022 mean net overnight return <= 0 or NW t < 1.5.
3. Fewer than 2 of QQQ/IWM/EFA with V1 net Sharpe above their buy-and-hold Sharpe.
4. SPY V1 break-even cost < 1.5 bp per side.
