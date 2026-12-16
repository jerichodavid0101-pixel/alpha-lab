# E046: Insider selling clusters   (hypothesis H044)
Registered before any results were computed (see git commit time). Mirror of E009 (purchase clusters, rejected)
on the sell side.

## Hypothesis and mechanism
Single insider sales are mostly liquidity/diversification, but when several insiders sell large amounts in the
same month the sale is more likely information-driven (they know the outlook is worse). Markets under-weight
Form 4 sales because sales are "usually uninformative", so clustered-sale stocks underperform.

## Data
SEC DERA insider datasets 2006q1-2022q4 (same source as E009): Form 4 non-derivative trades with TRANS_CODE 'S'
(open-market sale), disposition 'D', price > 0. Public date = FILING_DATE. Prices: EODHD survivorship-free monthly
panel. Note: 10b5-1 plan flags were not in the data before 2023, so planned sales cannot be excluded.

## Signal and portfolio (same machinery as E009)
Cluster event for issuer i in month t: >= 3 distinct reporting owners with sales filed in month t and total value
>= $1M. Hold (short) all event stocks for H months from the month-end close; excess return = stock minus the
equal-weight mean of its month-end dollar-volume decile; cost 30 bp per side on turnover; the strategy return is
the negative of the event portfolio's excess return, net of costs.
- V1 (primary): H = 3, >= 3 insiders, >= $1M.  V2: H = 1.  V3: H = 6.  V4: >= 2 insiders, >= $250k, H = 3.
n_variants = 4.

## Rejection criteria (any one rejects H044)
1. V1 short-strategy net mean NW t < 2.0.
2. V1 2013-2022 short-strategy net mean <= 0.
3. Fewer than 15 names held on average.
4. Effect absent outside the two smallest dollar-volume deciles (top-8 deciles excess >= 0).
