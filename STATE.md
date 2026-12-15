# STATE  (single source of truth for the relay)

phase: running
lease: 2026-12-15T02:11Z shift-E004
campaign_started_utc: 2026-12-14T23:30Z
lab_branch: claude/project-thread-gx7ejv

## Progress
- Hypotheses registered: 31 (HYPOTHESES.csv). Experiments run: 3 (E001-E003 all rejected). Cumulative variants tested: 12.
- Survivors: none yet.

## Last session
- 2026-12-15 01:10Z shift: E003 VIX term structure REJECTED (alpha t 1.14, no info beyond vol
  management, only 2008/2020 help).
- 2026-12-15 00:10Z shift: E002 turn-of-month REJECTED (SPY TOM-minus-other t 1.35, 2008-22 t 0.34,
  TOM-only Sharpe 0.41 < buy-hold 0.58; strong pre-1993 then decayed). Deprioritised H019/H021.
- 2026-12-14 bootstrap: toolkit, 30 hypotheses, E001 month-end rebalancing REJECTED.

## Next up
- E004 / H012 crypto perpetual funding-rate carry (Binance public data: data.binance.vision monthly
  fundingRate files for BTCUSDT/ETHUSDT + spot klines). New asset class, many independent 8h
  observations, a clear structural mechanism (retail leverage demand). Register: delta-neutral long spot
  / short perp when trailing funding > 0; also test whether extreme funding predicts spot returns.
  Costs: 10 bps per leg per rebalance (taker fees) + note US-person execution caveat.
- Then H026 Treasury month-end index extension (TLT/IEF last days), H014 insider clusters and H015
  earnings drift with EODHD (keys present).
- Lesson so far: avoid single-index regime timers (too few independent episodes).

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
