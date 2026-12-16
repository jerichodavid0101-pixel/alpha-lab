# EF-014 Mosaic Signals

50 pre-registered multi-condition ("mosaic") stock signals, each rare per stock (0.01-1.5 per 1,000 stock-days)
but firing somewhere in the US market on most days, tested 2018-2026 and then tracked forward every trading day.

- `PROTOCOL.md` pre-registration (data, trade rules, splits, statistics, decision labels)
- `HYPOTHESES.md` the 50 v1 hypotheses (code: `scripts/hypotheses.py`, frozen sha in the file)
- `LEADERBOARD.md` ranked results; `results/S01..S03*.csv` raw stage tables
- `registry/STATUS.csv` current status of every version; `registry/REFINEMENT_LEDGER.csv` every later candidate
- `REFINEMENT_PROTOCOL.md` rules for the daily improve loop
- `forward/` append-only daily signals, scored outcomes, forward leaderboard, daily reports
- `validated/HOLDOUT_LOG.md` every holdout look

Rebuild history: `python3 EF-014/scripts/fetch_panel.py && python3 EF-014/scripts/fetch_ref.py && python3 EF-014/scripts/panel.py`,
then build `F.pkl` (see `features.build`) and run `s01_screen.py`, `s02_validate.py VAL`, `s02_validate.py HOLD`.
Daily: `python3 EF-014/scripts/daily_run.py` (needs `MASSIVE_API_KEY`; fetches its own ~2.2-year window).
