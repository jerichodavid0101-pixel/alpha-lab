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

## VAL result (2026-12-16) — both FAIL
- C1: n 8 (criterion 1 needs 30), net +0.25%/trade, 7 of 8 wins, CI90 [-0.14, +0.60]. Fails 1, 2, 5a, 5b.
- C2: n < 5 in VAL. Fails 1.
VAL 2013-2018 was a calm regime; the rule almost never fires there, so VAL is underpowered, not contrary.

## Protocol amendment A1 (declared 2026-12-16 BEFORE any C1/C2 HOLD computation)
Under §1 neither candidate earns a HOLD look. Because VAL cannot power a test of a stress-only rule, one
extra look is registered for C1 only, on HOLD 2019-2024, with the same §1 criteria (n >= 30 replaced by
n >= 20, stated now). The result can at most raise C1 to PROMISING, never to VALIDATED HISTORICALLY,
because the protocol was amended. Disclosure: the baseline V1.0 HOLD results (B01) were already seen,
including its weak 2020 and 2022 years, so HOLD is not fully blind for a subset rule of V1.0.
C2 stays closed (it is a subset of C1 with one more fitted filter).
