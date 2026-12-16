# EF-013 checkpoint — 2026-12-16 (session 1, complete)

State: **research complete; V1.0 terminated; C1 in forward paper tracking only.**

Resume from: branch `claude/ef-013` of jerichodavid0101-pixel/alpha-lab (built on the lab branch
`claude/project-thread-gx7ejv`; touches only EF-013/). Copy also in project files /mnt/project-files/EF-013/.

Rebuild data: see DATA_MANIFEST.md (raw data is gitignored). Then any script in EF-013/scripts runs standalone:
r01_reproduce → a01_data_quality → b01_baseline_history → dev_families → dev_k_regress → dev_candidates → v01_val →
h01_hold_c1 (refuses a second look) → r02_robustness → e01_intraday → log_intraday → w01_winners_losers → k11_vol →
x01_capital → log_hfamily → leaderboard.

Locked: HOLD has been used once for V1.0 (B01) and once for C1 (A1). Do not run any new rule on 2019-2024 as
validation; new ideas must start on DEV or go straight to forward tracking.

Next actions (only if wanted):
1. Run `python3 EF-013/scripts/forward_track.py` after US closes (or schedule it) to grow FORWARD_LOG.csv.
2. Fix the EODHD key (HTTP 401) to get a second pre-2017 price source and re-run r01/b01 as a provider check.
3. If options/flow data becomes available, test the dealer-gamma and ETF-flow mechanisms (currently BLOCKED).
