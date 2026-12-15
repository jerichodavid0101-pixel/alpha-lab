# STATE  (single source of truth for the relay)

phase: running
lease: 2026-12-15T05:11Z shift-E007
campaign_started_utc: 2026-12-14T23:30Z
lab_branch: claude/project-thread-gx7ejv

## Progress
- Hypotheses registered: 31 (HYPOTHESES.csv). Experiments run: 6 + 1 holdout look. Cumulative variants tested: 24.
- Survivors: S001 funding carry passed discovery+robustness, but holdout 2023-26 CAGR 3.5% < T-bills.
  No paper-trading candidates yet. Candidate: H026 Treasury month-end (E006), E007 robustness next.

## Last session
- 2026-12-15 04:10Z shift: E006 Treasury month-end CANDIDATE (TLT last 3 days +13 bp/day, t 4.1, no decay;
  scales with duration). Caveat: ex-dividend dates sit in the window; price-only ex-div TLT still t 2.27.
  E007 prereg committed (futures, other bond ETFs).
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
- E007 robustness of Treasury month-end effect (prereg committed: experiments/E007_treasury_monthend_robustness/
  prereg.md). Do not change criteria. If it passes: freeze S002 (rules: long TLT or ZN over L-2..L) and do
  its single holdout look.
- Then H015 earnings drift and H014 insider clusters with EODHD (check plan quota first), H032.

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
