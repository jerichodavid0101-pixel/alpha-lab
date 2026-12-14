# STATE  (single source of truth for the relay)

phase: running
lease: none
campaign_started_utc: 2026-12-14T23:30Z
lab_branch: claude/project-thread-gx7ejv

## Progress
- Hypotheses registered: 30 (HYPOTHESES.csv). Experiments run: 0.
- Survivors: none yet.

## Last session
- 2026-12-14: bootstrap session. Built lab/ toolkit (data loaders with provenance, evaluator with
  holdout guard, Newey-West t, block bootstrap CI, deflated Sharpe, break-even cost). Registered 30
  hypotheses. Ran E001 (see below once filled).

## Next up
- E001 / H001 month-end rebalancing reversal (highest priority: strong forced-flow mechanism, free data).

## Blockers
- Stooq intermittently returns empty from this environment; Yahoo is primary.
- FOMC / Treasury auction calendars: federalreserve.gov and treasurydirect.gov are not on the network
  allowlist. Use hardcoded/derived calendars or ask Jericho to allow the host.

## Decisions log
- 2026-12-14: holdout locked from 2023-01-01. Default cost 2 bps per unit turnover for liquid ETFs,
  stress at 5 bps; 10+ bps for crypto spot incl. fees.
