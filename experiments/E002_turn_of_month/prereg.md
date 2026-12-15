# E002: Turn-of-month equity drift   (hypothesis H002)
Registered: 2026-12-15T00:15Z, before any results were computed.

## Hypothesis and mechanism
Payroll-driven retirement contributions, month-start fund inflows and month-end window dressing
concentrate equity buying around the turn of the month. Prediction: index returns on turn-of-month
(TOM) days exceed returns on other days. E001 showed a large day-1 equity effect, motivating this test.

## Data
Yahoo adjusted closes. Primary: SPY 1993-02 .. 2022-12. Consistency (not truly out-of-sample; TOM
was documented on pre-1987 data by Ariel 1987): ^GSPC price index 1950 .. 1992.
Cross-market: IWM (2000+), EFA (2001+), EWJ (1996+), QQQ (1999+), all to 2022-12.

## Rules
Trading-day calendar per instrument. Day index: L = last trading day of month, +1..+n = first n
trading days of the next month. TOM window W = set of days whose return is earned.
Strategy: weight 1 in the asset on TOM window days (set at prior close), 0 (cash, earning 0) otherwise.

## Variants (n_variants = 4)
- W1 (primary): days L, +1, +2, +3 (entered at close of L-1, exit close of +3).
- W2: L, +1.
- W3: L-1, L, +1, +2.
- W4: +1, +2, +3.

## Costs and execution
MOC orders, 2 bps per unit turnover (each month: 1 in, 1 out = 2 units). Stress at 5 bps.
Delayed-entry sensitivity: W1 entered one day later (earn +1..+3).

## Primary metric
Difference in mean daily return TOM vs non-TOM days (Welch t and Newey-West t of the TOM-minus-
non-TOM regression slope), W1 strategy net Sharpe vs buy-and-hold Sharpe, break-even cost.

## Rejection criteria (any one rejects H002)
1. SPY 1993-2022 W1: TOM-minus-other difference NW t < 2.0.
2. Second half (2008-2022) difference negative or t < 1.0 (decayed).
3. W1 net Sharpe (cash days earn 0) below buy-and-hold SPY Sharpe over same period, i.e. no improvement in
   risk-adjusted terms after costs.
4. Break-even cost < 6 bps per unit turnover.
5. Fewer than 2 of 4 cross-market ETFs show a positive difference with t >= 1.

## Planned robustness follow-up if it passes
Survivorship-free single-stock version (EODHD large caps), TOM effect on bonds (TLT), interaction with
month-end rebalancing (H031), and a cost-realistic futures implementation note.
