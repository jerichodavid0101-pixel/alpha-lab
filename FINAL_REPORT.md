# Final report — alpha-lab campaign 1 (2026-12-14 to 2026-12-15)

Status: campaign 1 complete (25 experiments, 2 holdout looks). Update 2026-12-16: cross-asset time-series
momentum (E026-E027) passed discovery and 3 of 4 robustness tests (incl. a fresh futures universe, t 2.27)
but failed the deflated-Sharpe bar (0.12 with 105 trials). Not frozen; strongest robust result, small (~3%/yr
at 5% vol). Watchlist. The lab keeps running from the queue in
STATE.md; this report is updated if anything changes the conclusions.

## 1. Executive summary
**No strategy has shown a credible, tradable edge out of sample.** That is the main result.

- 40 hypotheses registered, 25 pre-registered experiments, 97 variants counted as trials, discovery data
  before 2023 only. The 2023-2026 holdout was opened exactly twice, once per frozen survivor.
- Two strategies passed discovery and robustness and were frozen:
  - **S001 crypto funding carry** (long spot / short perpetual, BTC+ETH). Discovery CAGR 10.4% with tiny
    drawdowns. Holdout 2023-26: CAGR 3.5%, below T-bills in 3 of 4 years. The edge is real but has been
    competed down to less than cash.
  - **S002 Treasury month-end buying** (long Treasuries over the last 3 trading days). Discovery t 4.1 on TLT
    and 4.3 on 10y futures, 1990-2022. Holdout: TLT t 0.8, futures t 0.1. Not confirmed.
- Sector betting-against-beta first looked like a candidate (t 2.11), but a data audit found that two sector
  histories had been truncated by a loader bug; on full data it is t 0.38 (rejected). See
  results/AUDIT_2026-12-16.md.
- Everything else (calendar effects, VIX timing, stock reversal, insider buying, earnings drift, intraday
  momentum, Russell reconstitution, vol management, overnight returns, credit and commodity lead-lags,
  ex-dividend effects, quarter-end effects, real-yield gold timing) was rejected in discovery.
- Two recurring lessons: (a) several effects that are famous in the literature were strong before ~2012 and
  have since faded (insider buying, turn-of-month, Treasury month-end); (b) striking post-hoc patterns
  (post-ex-dividend t -3.4) failed on fresh data.

## 2. Hypotheses investigated
All 40 are in HYPOTHESES.csv with mechanism, data and status. Counts: 20 rejected, 2 frozen and failed the
holdout (H012, H026), 1 watchlist (H037), 1 blocked (H011, data host), 16 still queued.

## 3. Experiments completed
All in EXPERIMENTS.csv; each has experiments/E###_*/prereg.md (committed before the run; git commit time is
the authoritative registration time) and results/E###.md + .json.

| Exp | Hypothesis | Primary t | Verdict |
|---|---|---|---|
| E001 | Month-end stock/bond rebalancing | -0.37 | rejected |
| E002 | Turn-of-month | 1.35 | rejected |
| E003 | VIX term structure | 1.14 | rejected |
| E004-E005 | Crypto funding carry | 8.3 | frozen S001 -> holdout below T-bills |
| E006-E007 | Treasury month-end | 4.1 | frozen S002 -> holdout not confirmed |
| E008 | 1-month stock reversal | -1.91 | rejected |
| E009 | Insider purchase clusters | 0.27 | rejected |
| E010 | Insider buying, liquid stocks | 0.91 | rejected (worked to 2012) |
| E011 | Intraday momentum into close | -0.05 | rejected |
| E012 | Post-earnings drift | 0.48 | rejected |
| E013 | Cross-sectional funding carry | 0.56 | rejected |
| E014 | Russell reconstitution | 2.11 | rejected (borderline) -> H037 watchlist |
| E015 | Vol-managed exposure | 0.64 | rejected |
| E016 | Overnight returns | Sharpe 0.45 | rejected |
| E017 | Credit-spread lead | -0.70 | rejected |
| E018-E019 | Ex-dividend effects | 1.99 / -0.83 | rejected; post-hoc pattern did not replicate |
| E020-E021 | Sector betting-against-beta | 0.38 (corrected) | rejected (earlier t 2.11 was a data bug) |
| E022-E023 | Quarter-end / quarter-start | -1.93 / 1.41 | rejected |
| E024 | Real-yield gold timing | 1.39 | rejected |
| E025 | Copper/gold lead for yields | 0.59 | rejected |
| E026-E027 | Cross-asset time-series momentum | 2.61 / futures 2.27 | robust, fails deflated Sharpe -> watchlist |
| E028 | Commodity ETF roll pressure | 0.99 | rejected |
| E029 | Crypto weekend reversal | -1.72 | rejected |
| E030 | Jobs-report-day equity premium | 1.83 | rejected |
| E031 | Small-cap 1-month reversal | -2.35 | rejected (costs) |
| E032-E033 | Month-end stock/bond rebalancing, fresh markets | pooled 3.06; mechanism t 6.4 | fails 10 bp cost stress -> watchlist |
| E034 | Mid-month Treasury coupon reinvestment | 1.91 | rejected |
| E035 | Crypto pre-funding-hour pressure | 1.11 | rejected |
| E036 | Option-expiration week | -0.07 | rejected |
| E037 | Pre-holiday effect | 0.89 (1950-92: 6.76) | rejected (faded) |
| E038 | Sector ETF weekly reversal | 0.24 | rejected |
| E039 | Momentum seasonality overlay | 2.66 (Sharpe gain 0.18) | rejected (narrowly; post-hoc) |
| E040 | VIX futures roll yield (timed short VIXY) | 2.71 (DD -65%, alpha t 1.37) | rejected |
| E041 | FX carry via currency ETFs | -0.83 | rejected |
| E042 | Leveraged-ETF decay pair | 1.01 | rejected |
| E043 | Last-30-minute reversal overnight | 0.55 | rejected |
| E044 | GDX/GLD spread mean reversion | 1.83 | rejected (borderline) |
| E045 | Stand-alone executive-change 8-Ks (5.02) | 0.65 | rejected |
| E046 | Insider selling clusters (short) | -1.51 | rejected |
| E047 | Bitcoin CME weekend gap fill | -0.29 | rejected |
| E048 | Tax-loss January reversal, liquid losers | -1.01 | rejected |
| E049 | 52-week-high proximity | 0.27 | rejected |
| E050 | Dividend initiation drift | -0.29 | rejected |
| E051 | Earnings release timing (after-close PEAD) | 1.18 | rejected |
| E052 | Pre-market earnings reversal (fresh mid-caps) | -0.12 | rejected |
| E053 | Binance new-listing fade (short) | 0.09 | rejected |
| E054 | Net share issuance | 0.50 | rejected |
| E055 | Asset growth | 0.79 | rejected |
| E056 | Accruals | -1.06 | rejected |
| E057 | Gross profitability | 1.29 | rejected |
| E058 | Cash-flow yield value | 0.12 | rejected |
| E059 | Quality composite (issuance + asset growth + GP/A) | 1.38 | rejected (raised bar 2.5) |
| E060 | Country ETF momentum | -1.29 | rejected |
| E061 | Crypto weekly cross-sectional momentum | -0.74 | rejected |
| E062 | Yield-curve slope duration timing | 2.05 (predictive; no timing gain) | rejected |
| E063 | Weekly reversal, top-500 stocks | 0.40 | rejected |

## 4. Rejected strategies
REJECTED.md keeps every failure with numbers and the lesson. No failed test was rescued with filters.

## 5. Survivors ranked by evidence quality
1. **S002a Treasury month-end (TLT)** — strongest discovery evidence (33 years, several instruments, a
   structural mechanism), holdout kept a positive sign (+5.4 bp/day, about 40% of discovery) but t 0.8.
   Low-conviction watchlist.
2. **S001 crypto funding carry** — robust and real, but out-of-sample return below cash. Only interesting if
   the collateral can also earn T-bill yield on a permitted venue (H033, untested).
3. **H006 cross-asset time-series momentum** — robust in discovery (ETFs and futures), but too small to
   pass the deflated Sharpe with 105 trials. Holdout not opened.
4. **H031 month-end stock/bond rebalancing reversal** — replicated on 4 untouched market pairs and passes
   every mechanism check, but its ~11 bp/unit break-even fails the pre-registered 10 bp stress. Cheapest
   implementation (VTI/BND, EFA/BWX) is the one to track live. Holdout not opened.
5. **H037 Russell reconstitution pressure** — fits the mechanism, 1 event a year, cannot be judged on
   history; judge only on future events.
None of these is a confirmed edge.

## 6. Realistic returns and risks after costs
- S001 holdout: +3.5%/yr, vol 0.3%, max DD -0.3%, versus ~4.6% T-bills. Unmodelled risks: exchange default
  (FTX-style), auto-deleveraging, stablecoin depeg, margin calls on the short perp. Binance.com is not
  available to Canadian residents.
- S002a holdout: +1.1%/yr on top of cash, Sharpe 0.25, max DD -9%. Costs ~2 bp per turn; 12 round trips a
  year. Expected after-cost excess return if the effect is half its discovery size: roughly 1-2%/yr.
- Multiple-testing context: with 97 trials over ~20 years of monthly data, the best of 97 pure-noise
  strategies would be expected to show an annual Sharpe near 0.5. Only S001 and S002 clearly beat that in
  discovery, and both weakened in the holdout.

## 7. Reproducible code and data provenance
- lab/data.py (loaders + 20h cache, every fetch logged in data/PROVENANCE.csv), lab/evaluate.py (holdout
  guard, Newey-West t, deflated Sharpe, block bootstrap, break-even cost), lab/panel.py.
- Committed panels: data/panels/us_monthly.parquet (survivorship-free US stocks 2000-2022 from EODHD bulk,
  delisted included), insider purchases 2006-2022 (SEC Form 345), 8-K item 2.02 earnings dates.
- Sources and their limits: DATA_SOURCES.md. Compute and API use: RESOURCE_LOG.md.
- Re-run any experiment with `python experiments/E###_*/run.py` (needs EODHD/Massive keys in env vars for
  the few that fetch from them; most use Yahoo, FRED, SEC and Binance public data).

## 8. Remaining uncertainties
- Holdout power is low (4 years); "not confirmed" is not proof the effects are gone.
- Yahoo continuous futures splice at rolls; adjusted ETF prices depend on Yahoo's dividend adjustments
  (cross-checked against EODHD where it mattered).
- FRED series are latest-vintage; only unrevised market series were used.
- Some sector histories start in 2002 on Yahoo (XLP, XLU), shortening those samples.
- Not tested for lack of data access: FOMC and Treasury auction calendars (hosts not allowlisted), option
  data, intraday data before 2017 (Massive plan), fundamentals and earnings estimates (EODHD plan).

## 9. Paper-trading candidates
**None confirmed.** If Jericho wants something to track live at zero cost, the only reasonable choice is
S002a (long TLT from the close 4 trading days before month end to the last close), as a monitoring exercise,
not an expected profit. No orders have been or will be placed by the lab.

## 10. Recommended next campaign
1. Data that could reveal less-competed effects: options (implied vol, skew, expiry flows), futures term
   structure with proper contract rolls, and fundamentals/estimates (needs a plan upgrade; would need
   Jericho's approval to spend).
2. Allow treasurydirect.gov / api.fiscaldata.treasury.gov and federalreserve.gov to test the auction cycle
   (H011) and pre-FOMC drift (H005), two of the better-documented structural effects.
3. Test H033 (carry + yield-bearing collateral) only if a venue Jericho can legally use offers it.
4. Re-judge S002a and H037 on new events after 2026 rather than more history.
5. Keep the same discipline: pre-registration, counting trials, one holdout look.
