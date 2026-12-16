# EF-013 hypotheses and pre-registered validation rules

## §0 Partitions (fixed 2026-12-16 before any pre-2025 strategy outcome was computed)
| Partition | Dates | Use |
|---|---|---|
| DEV | 2000-05-26 – 2012-12-31 | All exploration, parameter search, filter design |
| VAL | 2013-01-01 – 2018-12-31 | One evaluation per candidate frozen on DEV |
| HOLD | 2019-01-01 – 2024-12-31 | Locked. One look per candidate that passes VAL (logged in validated/HOLDOUT_LOG.md) |
| EXPOSED | 2025-01-01 – 2026-12-15 | Already seen via the original report. Descriptive only, never used to select |
| FWD | 2026-12-16 onward | Prospective paper tracking (forward_tracking/) |

DEV holds the dot-com bust, GFC and euro crisis; VAL holds 2015-16 and 2018; HOLD holds COVID and 2022.
Regime analysis on VAL/HOLD periods is only done for already-frozen rules.

Exception, stated in advance: **baseline V1.0 is a fixed rule with no free parameters**, so it is
evaluated on every partition at once in experiment B01. That counts as its single holdout look.

## §1 Acceptance criteria (VALIDATED HISTORICALLY), fixed before any holdout look
A frozen candidate must pass ALL of the following on HOLD (and on VAL to be eligible for HOLD):
1. Sample: >= 30 trades in the partition (for VAL and HOLD each).
2. Statistical: mean net return (10 bp RT) > 0 with the lower bound of the 90% bootstrap CI > 0
   (one-sided 5%).
3. Cost robustness: mean net > 0 at 20 bp RT.
4. Economic significance vs control: mean gross return exceeds the unconditional IWM open-to-close
   mean over the same partition by >= 10 bp, AND exceeds the mean on matched control days
   (same SPY-return decile, no signal) by >= 10 bp.
5. Stability: mean net > 0 after removing the 3 best trades; no single calendar year > 50% of
   total net P&L.
6. Multiple testing: across DEV+VAL+HOLD, deflated Sharpe probability >= 0.90 using the number of
   variants in EXPERIMENT_LEDGER.csv at freeze time.
Criteria for the original baseline from the original report: not available (report not provided);
the same criteria apply to V1.0.

PROMISING on DEV requires: n >= 40, net mean > 0 at 10 bp, t >= 2.0, beats matched control.
REJECTED: DEV or VAL net mean <= 0, or the effect is explained by a control (matched days, SPY,
general market reversal). INCONCLUSIVE: positive but t < 2 or n < 40. BLOCKED: data unavailable.

## §2 Hypothesis register
See EXPERIMENT_LEDGER.csv for every variant tested (with partition). Families follow the mandate (A–J);
alternative hypotheses are family K.
