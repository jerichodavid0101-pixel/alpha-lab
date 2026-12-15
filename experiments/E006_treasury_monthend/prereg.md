# E006: Treasury month-end index-extension buying   (hypothesis H026)
Registered: 2026-12-15T04:15Z, before any results were computed.

## Hypothesis and mechanism
Bond indices (Bloomberg US Treasury / Aggregate) rebalance on the last business day of each month,
adding newly issued bonds and lengthening index duration. Passive and benchmarked managers buy
long-duration Treasuries into month end to match. Prediction: long Treasury returns are higher over the
last trading days of the month than on other days. This is distinct from E001 (stock/bond relative
rebalancing) and not driven by MTD performance.

## Data
Yahoo adjusted closes. Primary: TLT 2002-07 .. 2022-12. Out-of-time (pre-ETF): VUSTX (Vanguard long
Treasury fund) 1987 .. 2002-06. Cross-maturity: IEF (7-10y) 2002-2022. Placebo: SHY (1-3y; extension
effect should be small).

## Rules
Days indexed as in E002 (L = last trading day). Strategy: weight 1 on window days (set at prior close),
cash otherwise (earns 0). Diff test: OLS of daily return on window dummy, HAC (5 lags).

## Variants (n_variants = 4)
- W1 (primary): L-2, L-1, L.  W2: L only.  W3: L-4..L.  W4: L-2..L+1.

## Costs
2 bps per unit turnover (MOC, TLT spread ~1 bp). Stress 5 bps.

## Rejection criteria (any one rejects H026)
1. TLT W1 window-minus-other NW t < 2.0.
2. 2013-2022 TLT W1 diff negative or t < 1.0.
3. W1 break-even cost < 6 bps per unit turnover.
4. VUSTX 1987-2002 W1 diff negative or t < 1.0.
5. IEF W1 diff negative.

## Planned robustness follow-up if it passes
Duration-hedged version (long TLT / short IEF in duration units) to strip the rate premium; month of
large index extension (months with 30y auctions: Feb, May, Aug, Nov) vs others; Treasury futures.
