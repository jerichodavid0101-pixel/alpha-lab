# E057: Gross profitability   (hypothesis H062)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Gross profit scaled by assets is a clean measure of economic productivity; profitable firms earn higher returns
than unprofitable ones, and investors under-price that persistence (Novy-Marx 2013).

## Data
SEC XBRL annual frames CY2009..CY2021. Gross profit = us-gaap:GrossProfit when reported; otherwise revenue
(first available of RevenueFromContractWithCustomerExcludingAssessedTax, Revenues, SalesRevenueNet) minus cost
(first available of CostOfRevenue, CostOfGoodsAndServicesSold). Firms with neither (mostly banks/insurers) drop
out. Scaled by total assets from the instant frame of the fiscal-year-end quarter (E055 cache). Usable 4 months
after fiscal-year end, for at most 14 months. FY2022 excluded. Limitation: latest (possibly restated) values.
Ticker mapping, prices and portfolio machinery exactly as E056.

## Signal and portfolio
gpa = gross profit / assets; |gpa| > 3 dropped as errors. Eligible: price >= $5, dollar-volume decile >= 2.
Excess vs dollar-volume decile mean, monthly rebalance, equal weight, 30 bp per side on turnover per leg.
- V1 (primary): long highest-gpa decile, short lowest-gpa decile.
- V2: long-only highest decile.
- V3: short-only lowest decile.
- V4: V1 within the top-500 dollar-volume names.
n_variants = 4. NW t (3 lags). Months 2010-05 .. 2022-11.

## Rejection criteria (any one rejects H062)
1. V1 net NW t < 2.0.
2. V1 net mean <= 0 in 2017-2022.
3. V1 break-even cost < 30 bp per side.
4. Fewer than 30 names per leg on average.
