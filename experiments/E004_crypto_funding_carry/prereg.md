# E004: Crypto perpetual funding-rate carry   (hypothesis H012)
Registered: 2026-12-15T02:20Z, before any results were computed.

## Hypothesis and mechanism
Retail demand for leveraged long exposure via perpetual swaps keeps funding rates positive on average;
shorts are paid to provide that leverage. A delta-neutral position (long spot, short perp) earns the
funding with little directional risk. Secondary hypothesis: extreme positive funding signals crowded
longs and predicts negative spot returns.

## Data
Binance public data (data.binance.vision): BTCUSDT and ETHUSDT spot daily klines, USD-M perpetual daily
klines, 8-hourly funding rates. 2020-01 .. 2022-12 (perp files start 2020-01). Holdout months are not
downloaded.

## Rules
Daily bars at 00:00 UTC. Daily funding F_d = sum of the funding prints in (d-1 00:00, d 00:00].
Asset returns: spot close-to-close; perp_long = perp close-to-close minus F_d (a long pays funding).
Carry position per coin: +0.5 spot, -0.5 perp (gross 1). Equal weight BTC and ETH (gross 1 total).
Signals use funding known at the decision close only (evaluator shifts weights one day).

## Variants (n_variants = 4)
- V1 (primary): carry always on.
- V2: carry on for a coin only when its trailing 3-day mean funding > 0.
- V3: carry on only when trailing 3-day mean funding > 0.01% per 8h (about 11% a year).
- V4 (directional, separate question): short spot (-1) for next day when trailing 3-day funding exceeds
  its expanding 80th percentile (past data only, >= 90 days history), else flat.

## Costs and execution
7.5 bps per unit turnover (Binance taker ~5 bps perp, ~7.5-10 bps spot). Stress 15 bps. Basis risk is
captured because perp price returns are used. Not modelled: exchange default risk (e.g. FTX 2022),
margin calls on the short perp during spikes, borrowing nothing. Execution caveat: Binance.com is not
available to US/Ontario persons; a live version would need a permitted venue (e.g. CME basis or a
regulated exchange), whose funding may differ.

## Primary metric
V1 net annualised return, Sharpe, NW t, max drawdown, break-even cost.

## Rejection criteria (H012 carry; any one rejects)
1. V1 net Sharpe < 1.0 or NW t < 2.0.
2. V1 net return in calendar 2022 negative.
3. V1 max drawdown worse than -10%.
4. V1 break-even cost < 20 bps.
5. V1 net annual return < 4% (not worth the capital and counterparty risk vs T-bills).
V4 is judged separately: reject if NW t < 2.0 or 2022 sign differs.

## Planned robustness follow-up if it passes
More coins (survivorship: use coins listed by 2020 incl. later-delisted), 8-hour resolution, a
regulated-venue proxy (CME BTC futures basis via Yahoo BTC=F vs spot), then the one holdout look.
