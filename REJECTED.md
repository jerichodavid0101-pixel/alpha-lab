# Rejected strategies (negative results are preserved on purpose)

Each entry: experiment id, hypothesis, key numbers, which rejection criterion fired, lessons.

## E001 / H001 Month-end stock/bond rebalancing reversal (2026-12-14)
- Primary (SPY/TLT, sign of MTD stock-minus-bond return, hold last 3 days + first day of next month):
  net Sharpe -0.07, NW t -0.37, 245 events, break-even 0.2 bp. Delayed entry negative.
- Fired criteria 1, 3, 4. Same result for SPY/IEF and VFINX/VUSTX (1990-2022).
- Lesson: the first trading day of the month dominates (equity day-1 strength). Months with the
  largest rebalancing need (V3) performed worst, which contradicts the mechanism. Exit-at-month-end
  variant (V2) was positive (t 1.6 SPY/TLT, 2.3 VFINX/VUSTX) but is a post-hoc pick; spun off as H031.

## E002 / H002 Turn-of-month equity drift (2026-12-15)
- SPY 1993-2022, days L..+3: TOM-minus-other +4.4 bp/day, NW t 1.35; 2008-2022 t 0.34. TOM-only net
  Sharpe 0.41 vs buy-and-hold 0.58. Cross-market (IWM, EFA, EWJ, QQQ) all t < 1.3.
- Fired criteria 1, 2, 3, 5. Pre-1993 ^GSPC t 6.4: classic post-publication decay.
- Lesson: famous calendar effects in index ETFs are largely arbitraged; deprioritise pure-calendar
  hypotheses (H021 pre-holiday, H019 OPEX) unless a forced-flow mechanism is still growing.
