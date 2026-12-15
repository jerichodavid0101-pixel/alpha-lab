# E021: Robustness of sector betting-against-beta (H024 candidate from E020)
Registered before any results were computed (see git commit time). Rules frozen from E020 V1:
9 SPDR sectors, trailing 252d beta vs SPY, long 3 lowest / short 3 highest, legs scaled to beta 1,
monthly, returns in excess of DTB3, 3 bp per unit turnover. Discovery data only (< 2023).

## Tests (n_variants = 4)
- R1 Duration control: regress V1 monthly excess returns on SPY and TLT excess returns (TLT from 2002-08;
  sample 2002-09..2022-12). Report alpha and NW t.
- R2 Cost stress: 10 bp per unit turnover.
- R3 Crisis exclusion: drop 2008-09..2009-06 and 2020-02..2020-06; report mean and NW t.
- R4 Fresh universe: same rules on Vanguard sector ETFs (VAW VDE VFH VIS VGT VDC VPU VHT VCR, 2004-02+),
  beta vs VTI (fallback SPY).

## Pass criteria for freezing as survivor (all must hold)
1. R1 alpha > 0 with NW t >= 1.5 (premium not explained by duration).
2. R2 net mean > 0 with NW t >= 1.5.
3. R3 mean > 0 with NW t >= 1.5.
4. R4 mean > 0 with NW t >= 1.0 (heavily overlapping holdings, so only a direction/stability check).
If all hold, freeze V1 as [S003] and run the 2023+ holdout once.
