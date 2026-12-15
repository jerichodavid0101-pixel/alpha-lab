# STATE  (single source of truth for the relay)

phase: running
lease: 2026-12-15T01:11Z shift-E003
campaign_started_utc: 2026-12-14T23:30Z
lab_branch: claude/project-thread-gx7ejv

## Progress
- Hypotheses registered: 31 (HYPOTHESES.csv). Experiments run: 2 (E001, E002 rejected). Cumulative variants tested: 8.
- Survivors: none yet.

## Last session
- 2026-12-15 00:10Z shift: E002 turn-of-month REJECTED (SPY TOM-minus-other t 1.35, 2008-22 t 0.34,
  TOM-only Sharpe 0.41 < buy-hold 0.58; strong pre-1993 then decayed). Deprioritised H019/H021.
- 2026-12-14 bootstrap: toolkit, 30 hypotheses, E001 month-end rebalancing REJECTED.

## Next up
- E003 / H004 VIX term-structure regime timing (^VIX/^VIX3M from 2006; ^VIX/^VXV). Risk-premium
  mechanism, not calendar; register: long SPY when VIX/VIX3M < 1 at close else cash; variants threshold
  0.9/1.0/1.1 and a continuous scaling; compare vs buy-hold and vs vol-managed (H022) benchmark.
- Then H026 Treasury month-end index extension (TLT last days), H012 crypto funding carry (Binance),
  H014/H015 single stocks with EODHD (keys present).

## Blockers
- Stooq intermittently returns empty from this environment; Yahoo is primary.
- FOMC / Treasury auction calendars: federalreserve.gov and treasurydirect.gov are not on the network
  allowlist. Use hardcoded/derived calendars or ask Jericho to allow the host.

## Schedule
- Hourly shift at :10 past each hour (scheduled task resumes the bootstrap session); daily summary to
  Jericho at 8:47 PM America/Toronto.
- EODHD_API_KEY and MASSIVE_API_KEY were added to the environment by Jericho on 2026-12-14.

## Decisions log
- 2026-12-14: holdout locked from 2023-01-01. Default cost 2 bps per unit turnover for liquid ETFs,
  stress at 5 bps; 10+ bps for crypto spot incl. fees.
