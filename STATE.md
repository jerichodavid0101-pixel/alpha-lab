# STATE  (single source of truth for the relay)

phase: running
lease: none
campaign_started_utc: 2026-12-14T23:30Z
lab_branch: claude/project-thread-gx7ejv

## Progress
- Hypotheses registered: 69 (HYPOTHESES.csv). Experiments run: 63 + 2 holdout looks. Cumulative variants tested: 249.
- Survivors: S001 funding carry passed discovery+robustness, but holdout 2023-26 CAGR 3.5% < T-bills.
- S002 Treasury month-end passed discovery+robustness; holdout NOT confirmed (TLT t 0.8, ZN t 0.1).
  No confirmed paper-trading candidates. Watchlist (low conviction): S002a.

## Last session
- 2027-01-02 01:47Z daily run: E063 weekly large-cap reversal REJECTED (net t 0.40; break-even 6 bp).
- 2027-01-01 01:47Z daily run: E062 curve-slope duration timing REJECTED (predictive t 2.05, but timing Sharpe = buy-hold).
- 2026-12-31 01:47Z daily run: E061 crypto weekly XS momentum REJECTED (t -0.74). 347 USDT pairs now cached.
- 2026-12-30 01:47Z daily run: registered H065-H069. E060 country ETF momentum REJECTED (t -1.29).
- 2026-12-29 01:47Z daily run: E059 quality composite REJECTED (t 1.38 vs raised bar 2.5; long-only t 1.97).
  Fundamentals line (E054-E059) closed.
- 2026-12-28 01:47Z daily run: E058 cash-flow yield REJECTED (L/S t 0.12).
- 2026-12-27 01:47Z daily run: E057 gross profitability REJECTED (L/S t 1.29; both legs right sign).
- 2026-12-26 01:47Z daily run: E056 accruals REJECTED (L/S t -1.06; high accruals outperform).
- 2026-12-25 01:47Z daily run: registered H060-H064. E055 asset growth REJECTED (L/S t 0.79; long leg t 1.76,
  same as E054 buyback leg).
- 2026-12-24 01:47Z daily run: E054 net issuance REJECTED (L/S t 0.50; buyback leg t 1.74 fading).
- 2026-12-23 01:47Z daily run: E053 Binance listing fade REJECTED (median -25% vs BTC but mean short t 0.09).
- 2026-12-22 01:47Z daily run: E052 pre-market reversal on ranks 1001-2000 REJECTED (t -0.12; E051 pattern was noise).
- 2026-12-21 01:47Z daily run: E051 release timing REJECTED (after-close PEAD t 1.18); pre-market reversal
  (t -1.78, post-hoc) registered as H059 for a fresh cross-section.
- 2026-12-20 01:47Z daily run: E050 dividend initiations REJECTED (12m vs SPY t -0.29). Daily runs of Dec 18 and
  Dec 19 (UTC) were lost to an API error; Jericho told.
- 2026-12-17 01:47Z daily run: summary posted; E049 52-week high REJECTED (net t 0.27; momentum-neutral t -1.49).
- 2026-12-16 21:10Z shift: registered H051-H058. E048 tax-loss January reversal REJECTED (-0.96% net, t -1.01).
- 2026-12-16 20:10Z shift: E047 bitcoin CME gap fill REJECTED (fade net t -0.29; fill 67% vs 61% null).
- 2026-12-16 19:10Z shift: E046 insider selling clusters REJECTED (event excess +0.07%/mo, short net t -1.51).
  Built data/panels/insider_sales_2006_2022.parquet (2.33M Form 4 sales).
- 2026-12-16 18:10Z shift (ran long, ~80 min, due to SEC refetch): E045 stand-alone 5.02 8-Ks REJECTED (CAR20
  +0.09%, t 0.65). Built data/panels/sec_8k_all_items.parquet (720k 8-Ks). Fixed EODHD cache start bug.
- 2026-12-16 17:10Z shift: E044 GDX/GLD spread REJECTED narrowly (37 trades, +3.7%/trade, t 1.83, Sharpe 0.38).
- 2026-12-16 16:10Z shift: E043 last-30-min reversal REJECTED (SPY +1.5 bp net, t 0.55; QQQ/IWM same sign).
- 2026-12-16 15:10Z shift: E042 leveraged-ETF decay pair REJECTED (+1.4%/yr at 3% fee, t 1.01; negative at 6%).
- 2026-12-16 14:10Z shift: E041 FX carry via currency ETFs REJECTED (-0.17%/mo, t -0.83; 2008 -25%).
- 2026-12-16 13:10Z shift: registered H042-H050. E040 VIX roll yield REJECTED (Sharpe 0.74 but DD -65%,
  alpha vs SPY t 1.37, beta ~2).
- 2026-12-16 12:10Z shift: E039 momentum seasonality overlay REJECTED narrowly (Sharpe +0.18 < 0.2). H025 BLOCKED
  (no ETF NAV history).
- 2026-12-16 11:10Z shift: E038 sector weekly reversal REJECTED (+1.4 bp/wk, t 0.24).
- 2026-12-16 10:10Z shift: E037 pre-holiday REJECTED (1950-92 t 6.8; SPY 1993-2022 t 0.89, faded).
- 2026-12-16 09:10Z shift: E036 option-expiration week REJECTED (SPY diff -0.2 bp, t -0.07).
- 2026-12-16 08:10Z shift: E035 crypto pre-funding hour REJECTED (BTC +1.5 bp gross, t 1.11). Added spot_1h loader.
- 2026-12-16 07:10Z shift: E034 mid-month coupon reinvestment REJECTED (TLT t 1.91; 1990-2002 negative).
- 2026-12-16 06:20Z (same shift): E033 rebalancing robustness: mechanism R1 t 6.4, dose-response +73 vs -4 bp,
  ex-crisis t 3.5 PASS; 10 bp cost stress t 0.57 FAILS -> not frozen, watchlist. H041 (large-gap only) logged.
- 2026-12-16 06:10Z shift: E032 month-end rebalancing reversal on FRESH markets = CANDIDATE (Canada t 2.42,
  UK 1.95, EFA/BWX 3.18, VTI/BND 1.87, pooled +30 bp/event t 3.06). E033 robustness prereg'd.
- 2026-12-16 05:10Z shift: E031 small-cap reversal REJECTED (net -0.60%/mo, t -2.35; gross ~+0.4% eaten by costs).
- 2026-12-16 04:10Z shift: E030 jobs-day premium REJECTED (SPY diff t 1.83). Found + fixed Yahoo cache bug
  (start date ignored). Audit re-ran all Yahoo experiments: E020 sector BAB was a truncated-data artifact
  (t 2.11 -> 0.38); no other verdict changes. results/AUDIT_2026-12-16.md.
- 2026-12-16 03:10Z shift: E029 crypto weekend reversal REJECTED (BTC -22 bp gross/trade, slope t 0.05).
- 2026-12-16 02:10Z shift: E028 commodity roll REJECTED (USL-USO +17 bp net/event, t 0.99; UNG nil).
- 2026-12-16 01:47Z daily summary posted; decision card asks Jericho whether to open the TSMOM holdout.
- 2026-12-16 01:10Z shift: E027 TSMOM robustness: R1 futures t 2.27, R2 10bp t 2.40, R3 ex-crisis t 2.56 all
  pass; R4 deflated Sharpe 0.12 FAILS -> not frozen, watchlist. Jericho decided: holdout stays closed.
- 2026-12-16 00:10Z shift: E026 cross-asset TSMOM = CANDIDATE (V1 t 2.61, Sharpe 0.59, alpha t 2.32; all
  variants agree; 2013-22 t 1.40). E027 robustness prereg'd.
- 2026-12-15 23:10Z shift: wrote the full 10-section FINAL_REPORT.md (campaign 1 complete). No experiment.
- 2026-12-15 22:10Z shift: E025 copper/gold -> yields REJECTED (V1 t 0.59, ZN negative, slope t 1.11).
- 2026-12-15 21:10Z shift: E024 real-yield gold timing REJECTED (V1 t 1.39, alpha t 1.09). H011 auction
  cycle BLOCKED (TreasuryDirect / fiscaldata hosts not allowlisted).
- 2026-12-15 20:10Z shift: E023 quarter-start reversal ex-Jan REJECTED: seasonal diff t 2.28 but standalone
  strategy t 1.41, 50% hit. H040 momentum-seasonality overlay queued (low priority).
- 2026-12-15 19:10Z shift: E022 quarter-end window dressing REJECTED in sectors (V1 t -1.93, V2 t 0.15).
  Stock quarter-start reversal (V3, diff t 2.95) likely January effect -> H039 (ex-January) queued.
- 2026-12-15 18:10Z shift: E021 sector BAB REJECTED at robustness: alpha vs SPY+TLT t 1.44 (TLT beta 0.33,
  t 3.8). Costs, crisis exclusion, Vanguard replication all passed. Yahoo XLP/XLU start 2002.
- 2026-12-15 17:10Z shift: E020 sector BAB = CANDIDATE (V1 +0.53%/mo, t 2.11, Sharpe 0.42, alpha t 2.01; all
  variants agree). Fixed a financing bug (returns now excess of T-bills) before applying criteria. E021 prereg'd.
- 2026-12-15 16:10Z shift: E019 replication of post-ex weakness on 14 fresh ETFs FAILED (t -0.83). Ex-date inference
  validated against EODHD dividends (100% match).
- 2026-12-15 15:10Z shift: E018 ex-dividend REJECTED (pre-ex t 1.99); post-ex weakness t -3.4 -> H038 (test on
  a fresh ETF set). Yahoo returned HTTP 429 once; loader now falls back to query2.
- 2026-12-15 14:10Z shift: E017 credit-spread lead REJECTED (t -0.70; wrong sign 2013-22).
- 2026-12-15 13:10Z shift: E016 overnight vs intraday REJECTED (SPY net Sharpe 0.45 < buy-hold; premium real
  gross, eaten by daily costs).
- 2026-12-15 12:10Z shift: E015 vol-managed exposure REJECTED (1 of 6 assets, portfolio alpha t 0.64).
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
- FINAL_REPORT.md is written (campaign 1). Keep it updated if a result changes its conclusions.
- Next: H068 commodity ETF momentum (Yahoo single-commodity ETFs; few assets, many start 2006-2008). After that the
  queue is empty except H054 (NT 10-K refetch ~75 min) and blocked items: register a new batch H070+.
  H054 NT 10-K still needs a ~75 min resumable SEC refetch.
- Background jobs: default limit is 30 min; pass timeout up to 7200000 and make long fetches resumable.
- CADENCE CHANGE 2026-12-16 (Jericho): lab runs ONCE A DAY. Hourly shifts are off; the 8:47 PM Toronto (01:47Z)
  daily run posts the summary, then runs one shift.
- Rule from the audit: in every results file, print each series' first date and compare to its known inception.

## Blockers
- H025 bond ETF discounts: needs daily NAV history (not in Yahoo or EODHD plan).
- H011 auction cycle BLOCKED: needs treasurydirect.gov or api.fiscaldata.treasury.gov allowlisted (mention in daily summary).
- FRED: ICE BofA OAS series history is truncated (~3 years) on FRED; use Moody's BAA10Y/DBAA/DAAA.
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
- 2026-12-16: Jericho chose to keep the rules: no holdout look for TSMOM (H006 stays watchlist).
- 2026-12-14: holdout locked from 2023-01-01. Default cost 2 bps per unit turnover for liquid ETFs,
  stress at 5 bps; 10+ bps for crypto spot incl. fees.
