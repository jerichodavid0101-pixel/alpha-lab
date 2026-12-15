# E024: Real-yield momentum timing for gold   (hypothesis H023)
Registered before any results were computed (see git commit time).
Note: H011 (Treasury auction cycle) was skipped this shift: auction dates need TreasuryDirect or
fiscaldata.treasury.gov, both blocked by the network allowlist (logged in STATE.md Blockers).

## Hypothesis and mechanism
Gold has no cash flow, so its opportunity cost is the real yield. Real-yield moves are persistent (Fed cycles)
and gold investors (ETF flows) adjust slowly. Prediction: when the 10y TIPS real yield has been falling,
gold earns more next month than when it has been rising.

## Data
FRED DFII10 (10y TIPS real yield, market series, not revised), 2003-01..2022-12. Yahoo GLD (2004-11+);
GC=F gold futures (Yahoo continuous) as a cross-check. FRED DTB3 for cash.

## Rules
Month-end signal from DFII10 change; position in GLD for the next month, set at close.
- V1 (primary): long GLD if the past-1-month DFII10 change < 0, else short GLD (cash earns T-bill on margin,
  returns measured in excess of DTB3).
- V2: same with past-3-month change.  V3: long-or-cash (no short), 1-month signal.
- V4: V1 on GC=F futures (price returns, already excess), 2003-2022.
Costs 3 bp per unit turnover (GLD).  n_variants = 4.

## Rejection criteria (any one rejects H023, all on V1 unless stated)
1. Net excess-return mean NW t < 2.0 (lags 3).
2. 2013-2022 mean <= 0.
3. Alpha vs GLD excess return (spanning) t < 1.5.
4. V4 mean <= 0.
