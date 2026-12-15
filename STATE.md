# STATE  (single source of truth for the relay)

phase: running
lease: 2026-12-15T00:11Z shift-E002
campaign_started_utc: 2026-12-14T23:30Z
lab_branch: claude/project-thread-gx7ejv

## Progress
- Hypotheses registered: 31 (HYPOTHESES.csv). Experiments run: 1 (E001 rejected). Cumulative variants tested: 4.
- Survivors: none yet.

## Last session
- 2026-12-14: bootstrap session. Built lab/ toolkit (data loaders with provenance, evaluator with
  holdout guard, Newey-West t, block bootstrap CI, deflated Sharpe, break-even cost). Registered 30
  hypotheses. Ran E001: H001 month-end rebalancing REJECTED (primary NW t -0.37,
  break-even 0.2 bp). Day 1 of the month reverses the late-month move; spun off H031.

## Next up
- E002 / H002 turn-of-month equity drift: E001 showed a large day-1 effect, so testing it directly has
  the highest information gain. Pre-register windows (-1..+3 etc.), test SPY 1993-2022 and ^GSPC 1950-1992
  as out-of-time robustness, plus IWM/EFA.
- Then H004 VIX term structure, H026 Treasury month-end extension, H012 crypto funding carry.
- If EODHD_API_KEY / MASSIVE_API_KEY are present in the environment, prefer survivorship-free stock
  universes (H014, H015) when their turn comes.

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
