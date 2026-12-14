# E001: Month-end stock/bond rebalancing reversal   (hypothesis H001)
Registered: 2026-12-14T23:35Z, before any results were computed.

## Hypothesis and mechanism
Balanced funds, target-date funds and pensions rebalance to fixed stock/bond weights around month end.
If equities beat bonds month-to-date (MTD), rebalancers must sell equities and buy bonds near month end
(and vice versa). Prediction: the MTD relative winner underperforms the loser over the final trading
days of the month and the first trading day of the next month.

## Data
Yahoo adjusted closes. Primary: SPY and TLT (2002-07-30 .. 2022-12-31). Extended-sample robustness:
VFINX (S&P 500 index fund) vs VUSTX (long Treasury fund), 1987 .. 2022 (fund NAVs).
Discovery period ends 2022-12-31. Holdout (2023+) untouched.

## Rules
- Trading days per calendar month from the SPY calendar. Let L = last trading day of the month.
- Signal date t0 = 4th-to-last trading day (L-3) at close. D = MTD return(SPY) - MTD return(TLT), MTD
  measured from the previous month's last close to t0 close.
- Position s = -sign(D): weight on SPY = +s/... specifically w_SPY = -sign(D), w_TLT = +sign(D)
  (dollar-neutral spread, gross 2), entered at t0 close.
- Primary holding window: returns of L-2, L-1, L and first trading day of next month (4 days); flat
  otherwise.

## Variants (n_variants = 4)
- V1 (primary): all months, hold L-2..L+1.
- V2: all months, hold L-2..L (exit at month-end close).
- V3: only months where |D| exceeds the expanding 67th percentile of past |D| (past months only), hold L-2..L+1.
- V4: volatility-balanced legs (TLT leg scaled by trailing 60d vol ratio SPY/TLT, capped 0.5..2), hold L-2..L+1.

## Costs and execution
Signal uses t0 close; executable as MOC order at t0 close is a slight idealisation (signal uses the same
close). Sensitivity: also report V1 with entry one day later (t0+1 close, holding L-1..L+1).
Cost 2 bps per unit turnover base, 5 bps stress. Each event = 4 units of turnover round trip.

## Primary metric
V1 net Sharpe (annualised over all days), Newey-West t-stat of daily net returns, mean per-event return,
break-even cost.

## Rejection criteria (any one rejects H001)
1. V1 Newey-West t < 2.0 on 2002-2022 discovery data (net of 2 bps).
2. V1 mean event return has the opposite sign or t < 1.0 in the second half (2013-2022) -> decayed.
3. V1 break-even cost < 6 bps per unit turnover (less than 3x base cost).
4. Delayed-entry sensitivity has opposite sign (signal would be unexecutable).
Deflated Sharpe probability is reported for context (trials = cumulative variants in EXPERIMENTS.csv).

## Planned robustness follow-up if it passes
Extended sample VFINX/VUSTX 1987-2002 (out-of-sample in time), IEF instead of TLT, international
(EFA vs BNDX not long enough -> EFA vs TLT), and quarter-end vs non-quarter-end months.
