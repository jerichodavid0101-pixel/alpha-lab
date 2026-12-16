# E035: Crypto pre-funding-hour pressure   (hypothesis H013, restated to one mechanism)
Registered before any results were computed (see git commit time).
Restatement: H013 ("intraday/weekday seasonality") is too open-ended; scanning 24 hours x 7 days invites data
mining. This tests one mechanism-driven hour set.

## Hypothesis and mechanism
Binance USD-M perpetuals settle funding at 00:00, 08:00 and 16:00 UTC. When funding is positive, longs pay at
settlement, so some close or hedge just before it, and price dips in the hour before funding; when funding is
negative the reverse. Prediction: the spot return in the hour before settlement has the opposite sign to the
current funding rate.

## Data
Binance spot hourly klines BTCUSDT, ETHUSDT (data.binance.vision), 2020-01..2022-12; Binance perp funding history.

## Rules
H = hours starting 23:00, 07:00, 15:00 UTC. f = last funding rate known at the start of the hour.
- V1 (primary): BTC. Signal -sign(f) in H hours, flat otherwise. Gross return per trade; net of 8 bp per trade
  (perp taker 4 bp each way).
- V2: ETH, same.
- V3: BTC, regression of the H-hour return on f (HAC 5 lags), slope expected < 0.
- V4: BTC, only when |f| > 0.03% (strong funding).
n_variants = 4.

## Rejection criteria (any one rejects H013)
1. V1 gross mean per trade <= 0 or NW t < 2.0.
2. V1 net mean per trade <= 0.
3. V2 gross mean <= 0.
4. V3 slope >= 0.
