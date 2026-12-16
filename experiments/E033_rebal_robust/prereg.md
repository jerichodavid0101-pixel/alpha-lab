# E033: Robustness of the month-end rebalancing reversal (H031 candidate from E032)
Registered before any results were computed (see git commit time). Rules frozen from E032 (all four pairs).

## Tests (n_variants = 4)
- R1 Conditional vs unconditional: for each pair, regress the window spread return (equity minus bond, L-2..L)
  on a constant and -sign(D). The rebalancing story needs the -sign(D) coefficient > 0; the constant captures the
  unconditional month-end bond/equity drift (incl. E006's Treasury effect). Pooled across pairs (stacked, HAC).
- R2 Dose-response: pooled, split events by |D| above/below each pair's expanding median (past only). Larger
  month-to-date gaps need larger rebalancing, so the high-|D| half should earn more.
- R3 Ex-crisis: pooled series excluding 2008-09..2009-06 and 2020-02..2020-06.
- R4 Cost stress: 10 bp per unit on all pairs (40 bp per event).

## Pass criteria for freezing as survivor (all must hold)
1. R1 pooled -sign(D) coefficient > 0 with t >= 2.0.
2. R2 high-|D| mean > low-|D| mean.
3. R3 pooled mean > 0 with t >= 2.0.
4. R4 pooled mean > 0 with t >= 1.5.
If all hold, freeze as [S003] (all four pairs, equal-weight pool; primary implementation XIU/XBB and EFA/BWX)
and run the 2023+ holdout once.
