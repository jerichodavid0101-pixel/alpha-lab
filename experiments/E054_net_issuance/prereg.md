# E054: Net share issuance   (hypothesis H058)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Managers issue shares when they think the stock is expensive and buy back when it is cheap (Pontiff and
Woodgate 2008; Daniel and Titman 2006). Firms whose share count grows should underperform firms that shrink it.

## Data
SEC XBRL frames API, dei:EntityCommonStockSharesOutstanding, instant frames CY2010Q1I..CY2022Q3I (one call per
quarter, all filers). The frame end date is the calendar quarter; the value is the cover-page count of a 10-Q/10-K
filed later. Point-in-time rule: a frame is usable only from 3 months after its end date. CIK -> ticker mapping
from the SEC insider and 8-K panels already built (ISSUERCIK/ISSUERTRADINGSYMBOL, cik/sym). Prices: EODHD monthly
survivorship-free panel. Holdout 2023+ excluded.

## Signal
At month-end t: g = log(shares in the latest usable frame / shares in the frame 4 quarters earlier), with splits
removed using the EODHD split factor (monthly jumps > 15% in adjusted_close/close) over the same interval.
Observations with |g| > log(3) are dropped as data errors.

## Portfolio (E049 machinery)
Eligible: price >= $5, dollar-volume decile >= 2, signal available. Excess return = stock minus its dollar-volume
decile mean. Monthly rebalance, equal weight, 30 bp per side on turnover per leg.
- V1 (primary): long lowest-g decile (net buyers back), short highest-g decile (issuers), hold 1 month.
- V2: long-only lowest decile.
- V3: short-only highest decile (reported as the short's return).
- V4: V1 within the top-500 dollar-volume names.
n_variants = 4. NW t (3 lags). Sample months 2011-04 .. 2022-11.

## Rejection criteria (any one rejects H058)
1. V1 net NW t < 2.0.
2. V1 net mean <= 0 in 2017-2022.
3. V1 break-even cost < 30 bp per side.
4. Fewer than 30 names per leg on average.
