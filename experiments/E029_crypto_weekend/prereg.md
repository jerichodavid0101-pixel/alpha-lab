# E029: Crypto weekend overreaction and Monday reversal   (hypothesis H027)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Crypto trades 24/7 but institutional and TradFi-linked liquidity is thin on weekends. Weekend moves are made
by fewer, more retail traders and overshoot; when desks return on Monday the overshoot partly reverses.
Prediction: the Monday (UTC) return is negatively related to the Saturday+Sunday return.

## Data
Binance spot daily klines (data.binance.vision), BTCUSDT and ETHUSDT, 2017-09..2022-12 (UTC days).

## Rules
Weekend return W = close Sunday / close Friday - 1. Monday return M = close Monday / close Sunday - 1.
- V1 (primary): BTC. At Sunday close take position -sign(W) for Monday; flat otherwise. Cost 10 bp per unit
  turnover (enter + exit = 20 bp per trade).
- V2: same on ETH.
- V3: BTC regression of M on W (HAC, 2 lags), slope expected < 0.
- V4: BTC, trade only when |W| > 5% (large weekend moves).
n_variants = 4.

## Rejection criteria (any one rejects H027)
1. V1 net mean per trade <= 0 or NW t < 2.0.
2. V1 2021-2022 net mean <= 0.
3. V2 gross mean <= 0.
4. V3 slope >= 0 or t > -2.0.
