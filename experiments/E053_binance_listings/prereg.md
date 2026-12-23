# E053: Binance new-listing fade   (hypothesis H055)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
A Binance spot listing brings a burst of attention and retail buying. Once the attention fades, new coins should
underperform BTC over the next weeks. A short trade would earn that fade.

## Data
data.binance.vision spot daily klines (delisted pairs are kept, so there is no survivorship filter), listed via
the public S3 bucket index (api.binance.com is geo-blocked here: HTTP 451). Listing date of a base asset = the
first day any of its USDT, BTC, BNB or BUSD spot pairs has a daily kline. Events = base assets first listed
2019-01-01 to 2022-06-30 with a USDT pair (so 6-month windows end before the 2023 holdout). Returns from the
USDT pair; benchmark BTCUSDT.

## Strategy and variants (n_variants = 4)
Day 0 = first kline day (often partial). Enter at the close of day 1.
- V1 (primary): short for 30 days; return = -(coin return - BTC return) over days 1..31, minus 20 bp round trip
  and a borrow cost of 0.10% per day (36%/yr, typical margin rates for new coins) = 3.2% total.
- V2: short for 7 days (same costs per day).
- V3: short for 90 days.
- V4: long days 1..7 (the opposite: attention momentum), 20 bp round trip.
Inference: per-event means with t clustered by listing month; also median.

## Rejection criteria (any one rejects H055)
1. V1 net mean t < 2.0.
2. V1 net mean <= 0 in either 2019-2020 or 2021-2022H1 listings.
3. V1 net median <= 0 (result driven by a few crashes).
4. Fewer than 80 events.
