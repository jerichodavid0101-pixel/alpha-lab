# STATE  (single source of truth for the relay)

phase: running
lease: 2026-12-15T04:11Z shift-E006
campaign_started_utc: 2026-12-14T23:30Z
lab_branch: claude/project-thread-gx7ejv

## Progress
- Hypotheses registered: 31 (HYPOTHESES.csv). Experiments run: 5 + 1 holdout look. Cumulative variants tested: 20.
- Survivors: S001 funding carry passed discovery+robustness, but holdout 2023-26 CAGR 3.5% < T-bills.
  No paper-trading candidates yet.

## Last session
- 2026-12-15 03:10Z shift: E005 robustness passed (12 coins, weekly rebalance, post-peak > T-bills) ->
  froze S001 -> single holdout look: +3.5%/yr 2023-26, below T-bills in 3 of 4 years. Spawned H032, H033.
- 2026-12-15 02:10Z shift: E004 crypto funding carry CANDIDATE (BTC+ETH 2020-22: CAGR 10.1%, Sharpe 9.6,
  DD -0.8%, but 2022 only +1.2%). Contrarian funding signal (V4) rejected. E005 prereg committed.
- 2026-12-15 01:10Z shift: E003 VIX term structure REJECTED (alpha t 1.14, no info beyond vol
  management, only 2008/2020 help).
- 2026-12-15 00:10Z shift: E002 turn-of-month REJECTED (SPY TOM-minus-other t 1.35, 2008-22 t 0.34,
  TOM-only Sharpe 0.41 < buy-hold 0.58; strong pre-1993 then decayed). Deprioritised H019/H021.
- 2026-12-14 bootstrap: toolkit, 30 hypotheses, E001 month-end rebalancing REJECTED.

## Next up
- E006 / H026 Treasury month-end index-extension buying (TLT/IEF/ZROZ over last 3 days of month vs SHY;
  mechanism: Bloomberg index duration extension forces month-end buying of long bonds). Different from
  the rejected E001 (that was relative stock/bond MTD performance).
- Then H015 earnings drift and H014 insider clusters with EODHD (keys present; check plan quota first),
  H032 cross-sectional funding carry (judge vs T-bills, include delisted perps).
- Lessons: famous calendar effects decayed; regime timers too few episodes; crypto carry real but now ~cash.
  Always judge market-neutral strategies against T-bills, not zero.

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
