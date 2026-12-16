# E027: Robustness of cross-asset time-series momentum (H006 candidate from E026)
Registered before any results were computed (see git commit time). Rules frozen from E026 V1 (12m sign,
10%/vol / N, gross cap 3, monthly, excess of DTB3).

## Tests (n_variants = 4)
- R1 Fresh instruments: Yahoo continuous futures ES=F NQ=F ZN=F ZB=F GC=F SI=F CL=F HG=F 6E=F 6J=F, 2001-2022
  (price returns are already excess; enter after 13 months of history). Roll splices add noise, not bias in
  sign. Cost 2 bp per unit turnover.
- R2 Cost stress: E026 universe at 10 bp per unit turnover.
- R3 Ex-crisis: E026 V1 excluding 2008-09..2009-06 and 2020-02..2020-06.
- R4 Deflated Sharpe: E026 V1 monthly series, n_trials = cumulative variants (101 after E026 + 4 for E027 =
  105), trial Sharpe dispersion = std of the primary net Sharpes recorded in EXPERIMENTS.csv excluding crypto
  carry rows (whose Sharpes are not comparable).

## Pass criteria for freezing as survivor (all must hold)
1. R1 mean > 0 with NW t >= 1.5.
2. R2 mean > 0 with NW t >= 1.5.
3. R3 mean > 0 with NW t >= 1.5.
4. R4 deflated Sharpe probability >= 0.90.
If all hold, freeze E026 V1 as [S003] and run the 2023+ holdout once.
