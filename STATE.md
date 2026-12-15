# STATE  (single source of truth for the relay)

phase: running
lease: 2026-12-15T12:11Z shift-E015
campaign_started_utc: 2026-12-14T23:30Z
lab_branch: claude/project-thread-gx7ejv

## Progress
- Hypotheses registered: 31 (HYPOTHESES.csv). Experiments run: 14 + 2 holdout looks. Cumulative variants tested: 56.
- Survivors: S001 funding carry passed discovery+robustness, but holdout 2023-26 CAGR 3.5% < T-bills.
- S002 Treasury month-end passed discovery+robustness; holdout NOT confirmed (TLT t 0.8, ZN t 0.1).
  No confirmed paper-trading candidates. Watchlist (low conviction): S002a.

## Last session
- 2026-12-15 11:10Z shift: E014 Russell recon REJECTED (borderline: +60 bp t 2.11, 60% years positive);
  mechanism-consistent pattern logged as watchlist H037.
- 2026-12-15 10:10Z shift: E013 cross-sectional funding carry REJECTED (+0.5%/yr over all-coin carry, t 0.56;
  2022 below T-bills). Crypto-carry line closed.
- 2026-12-15 09:33Z shift (SEC date fetch ~30 min): E012 PEAD REJECTED (t 0.48). Earnings
  dates dataset committed (data/panels/earnings_8k202.parquet).
- 2026-12-15 09:10Z shift: E011 intraday momentum into the close REJECTED (SPY t -0.05; ~1 bp gross).
  Massive plan: minute history from ~2017 only (2016 and earlier 403).
- 2026-12-15 08:10Z shift: E010 insider buys in liquid stocks (daily, 22.5k events) REJECTED: worked
  2006-12 (t 3.1), gone 2013-22.
- 2026-12-15 07:10Z shift: fetched SEC insider datasets 2006-2022 (purchases parquet committed). E009 insider
  clusters REJECTED (t 0.27); post-hoc liquid-stock pocket -> H036.
- 2026-12-15 06:10Z shift: built survivorship-free EODHD monthly US stock panel 2000-2022 (committed,
  data/panels/). EODHD plan: EOD + bulk + delisted OK; earnings calendar and fundamentals are 403 (not in plan).
  E008 one-month reversal REJECTED (wrong sign, t -1.91).
- 2026-12-15 05:10Z shift: E007 robustness passed (ZN/ZB futures t ~4, TIP/GOVT/AGG t >3) -> froze S002 ->
  holdout look failed to confirm (TLT +5.4 bp t 0.8; ZN ~0).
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
- E015 / H022 volatility-managed exposure across asset classes: scale SPY, TLT, GLD, EFA, IWM, HYG daily by
  target-vol / trailing 21d realized vol (cap 1.5), compared with buy-and-hold scaled to the SAME average vol
  (Cederburg et al. critique). Primary: equal-risk portfolio of the vol-managed series vs unmanaged; criteria on
  spanning alpha t >= 2 per asset count and in 2008-2022 ex-2008/2020.
- Then H017 ex-dividend anomalies in high-yield ETFs, H020 credit-spread lead, H028 macro release-day premium
  (CPI/NFP dates are derivable: NFP = first Friday rule with exceptions -> use FRED release calendar via
  fred.stlouisfed.org/releases? check), H024 BAB in sector ETFs.

## Blockers
- Massive plan: 1-minute history from ~2017 only.
- EODHD plan excludes calendar/earnings and fundamentals endpoints (HTTP 403). Bulk EOD costs 100 calls each
  (100k/day limit; the 2000-2022 monthly panel used ~27.7k).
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
