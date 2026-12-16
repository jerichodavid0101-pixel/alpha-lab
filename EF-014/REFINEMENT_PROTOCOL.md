# EF-014 daily refinement protocol (binding on every scheduled run)

1. Never edit a registered hypothesis. A change is a new version (`H43.v2`) or a new id (`H51.v1`) in a new file
   `scripts/hypotheses_vN.py` (N = next batch number), with a one-line mechanism, committed BEFORE its outcomes are computed.
2. New versions may be screened on DEV (2018-2021) and VAL (2022-2023) only. HOLD (2024-01-02..2026-12-15) was used once
   on 2026-12-16 and is EXPOSED: never use it to select, tune or rank later versions. Forward data is never used to
   design the version being tracked.
3. Multiple testing across refinements: each new candidate must pass DEV with one-sided p <= 0.10 / k, where k is the
   cumulative number of refinement candidates ever screened (registry/REFINEMENT_LEDGER.csv), and VAL with p < 0.05
   and the same sign. Passing candidates start forward tracking with status CANDIDATE.
4. At most 2 new candidates per run, and only with a stated reason (a failure pattern in DEV/VAL trade anatomy, a
   new free data source, or a mechanism from the literature). No parameter sweeps.
5. Retirement on forward data: a tracked hypothesis with >= 40 forward trades and forward mean net excess < 0 with
   one-sided p < 0.10 (wrong direction) is RETIRED. FORWARD VALIDATED: >= 60 forward trades, mean net excess > 0,
   p < 0.10, BH-corrected across all forward-tracked versions.
6. Files in forward/ are append-only history; registry/STATUS.csv changes are committed with the reason.
7. Paper only. No orders, no purchases, no new paid data.
