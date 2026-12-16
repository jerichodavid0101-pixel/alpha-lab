# Frozen candidates (rules fixed on DEV 2000-2012 only; frozen 2026-12-16 before any VAL/HOLD look)

Trials before freeze: 79 DEV variants (EXPERIMENT_LEDGER.csv rows with partition DEV).

## [EF013-V2.0-C1] Joint-stress reversal  (from K07)
Signal day t: IWM close-to-close return minus SPY close-to-close return <= -1.00% AND SPY close-to-close
return <= -1.00% (raw closes, as V1.0). Long IWM at t+1 open, exit t+1 close, 10 bp RT. No stop.
Rationale (pre-stated): V1.0's edge on DEV is concentrated on market-wide down days; relative weakness adds
information only when the whole market is under stress (forced/risk-off selling hits small caps hardest).
DEV: n 76, net +0.80%/trade, t 2.30, matched-control excess +0.89%, ex-top-3 +0.48%. Pair version ~0 (t 0.56).

## [EF013-V2.0-C2] Joint-stress reversal, high-volatility only (from K10)
C1 AND VIX close on day t >= 25. Same execution.
DEV: n 58, net +1.15%/trade, t 2.61.

Evaluation order: VAL (2013-2018) once for both. Only a candidate passing every §1 criterion on VAL gets one
HOLD (2019-2024) look, logged in validated/HOLDOUT_LOG.md.
