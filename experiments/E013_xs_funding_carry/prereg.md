# E013: Cross-sectional crypto funding carry   (hypothesis H032)
Registered: 2026-12-15T10:15Z, before any results were computed.

## Hypothesis and mechanism
Leverage demand differs across coins and is persistent for days; concentrating the delta-neutral carry in
the coins paying the highest recent funding should earn more than holding the carry everywhere, enough to
beat T-bills. (E005: equal-weight carry 9.5%/yr 2020-22 but S001 only 3.5%/yr in 2023-26.)

## Data
Binance spot daily, USD-M perp daily, funding (lab.data.binance_monthly), 2020-01 .. 2022-12, coins: BTC ETH BNB
XRP ADA LTC LINK BCH EOS TRX XLM ETC DOT DOGE SOL; each coin enters once it has 30 days of perp history
(dynamic universe). T-bills: FRED DTB3.

## Rules
Daily per-coin carry return c = spot return - (perp return - funding) (E004 alignment), 0.5 notional per leg.
Signal at day close: trailing mean daily funding over N days. Hold carry in the selected coins, equal weight,
gross 1. Costs 7.5 bps per unit of leg turnover (entering/exiting a coin = 2 legs).

## Variants (n_variants = 4)
- V1 (primary): top tercile by 7-day funding, daily re-selection.
- V2: top tercile by 3-day funding.  V3: top half by 7-day.  V4: top tercile by 7-day, re-selected weekly (Mondays).
Benchmark: equal-weight carry in all available coins (no selection), same costs.

## Rejection criteria (any one rejects H032)
1. V1 net return minus T-bills < 3% a year (2020-07 .. 2022-12).
2. V1 minus benchmark daily difference: mean < 2%/yr or NW t < 2.0.
3. V1 2022 net return below the 2022 T-bill return.
4. V1 max drawdown worse than -10%.
