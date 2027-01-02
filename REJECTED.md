# Rejected strategies (negative results are preserved on purpose)

Each entry: experiment id, hypothesis, key numbers, which rejection criterion fired, lessons.

## E001 / H001 Month-end stock/bond rebalancing reversal (2026-12-14)
- Primary (SPY/TLT, sign of MTD stock-minus-bond return, hold last 3 days + first day of next month):
  net Sharpe -0.07, NW t -0.37, 245 events, break-even 0.2 bp. Delayed entry negative.
- Fired criteria 1, 3, 4. Same result for SPY/IEF and VFINX/VUSTX (1990-2022).
- Lesson: the first trading day of the month dominates (equity day-1 strength). Months with the
  largest rebalancing need (V3) performed worst, which contradicts the mechanism. Exit-at-month-end
  variant (V2) was positive (t 1.6 SPY/TLT, 2.3 VFINX/VUSTX) but is a post-hoc pick; spun off as H031.

## E002 / H002 Turn-of-month equity drift (2026-12-15)
- SPY 1993-2022, days L..+3: TOM-minus-other +4.4 bp/day, NW t 1.35; 2008-2022 t 0.34. TOM-only net
  Sharpe 0.41 vs buy-and-hold 0.58. Cross-market (IWM, EFA, EWJ, QQQ) all t < 1.3.
- Fired criteria 1, 2, 3, 5. Pre-1993 ^GSPC t 6.4: classic post-publication decay.
- Lesson: famous calendar effects in index ETFs are largely arbitraged; deprioritise pure-calendar
  hypotheses (H021 pre-holiday, H019 OPEX) unless a forced-flow mechanism is still growing.

## E003 / H004 VIX term-structure regime timing (2026-12-15)
- Long SPY only when VIX/VIX3M < 1 (2006-2022): net Sharpe 0.57 vs 0.53 buy-hold, alpha t 1.14,
  spanning alpha vs vol-managed SPY t -0.16, 2015-2022 t 0.54, delayed execution alpha t 0.60.
- Fired criteria 1, 2, 3. Gains come from 2008 and 2020 only.
- Lesson: term structure adds nothing beyond realized-vol scaling; regime timers on one index have
  ~2 independent episodes in 16 years, so they cannot reach significance. Prefer cross-sectional or
  high-frequency event designs with many independent observations.

## E004-V4 / H012 secondary: extreme funding predicts negative spot returns (2026-12-15)
- Short spot BTC/ETH for a day when 3-day funding exceeded its expanding 80th percentile: Sharpe -1.06,
  NW t -1.57, max DD -71%. Wrong sign: high funding coincided with continued rallies (momentum).
- Lesson: funding is a carry/payment, not a contrarian timing signal, at a daily horizon.

## E008 / H035 One-month reversal in liquid US stocks (2026-12-15)
- Top-1000 by dollar volume, long losers / short winners deciles, 2001-2022: -0.58%/month net, NW t -1.91,
  wrong sign in both halves. Top 500 and quintile versions also negative.
- Lesson: in liquid names, monthly losers continue to lose; liquidity-provision reversal needs shorter
  horizons (days) or illiquid stocks where costs eat it. 12-1 momentum works (t 1.8) but is a known factor
  with crash risk.

## E009 / H014 Insider purchase clusters (2026-12-15)
- >=2 insiders buying (>= $100k) in a month, held 3 months vs size-decile benchmark, 2006-2022: +0.03%/month
  net, t 0.27; 2013-2022 negative; break-even 35 bp per side.
- Lesson: the classic insider-buying premium is not visible net of small-cap costs in 2006-2022 at monthly
  entry. Possible pockets in liquid names (post-hoc) -> H036.

## E010 / H036 Insider purchases in liquid stocks, daily event study (2026-12-15)
- 22.5k events, 21-day SPY-adjusted net abnormal +0.14%/event, calendar-time t 0.91. Strong 2006-2012
  (t 3.1), gone 2013-2022 (t -0.43). IWM-adjusted and officer-only versions the same.
- Lesson: confirms E009. Public Form 4 purchase information is priced quickly since ~2013 (aggregators,
  Form 4 data feeds). Drop insider-flow ideas unless combined with a non-public-feed-like edge (not allowed).

## E011 / H007 Intraday momentum into the close (2026-12-15)
- SPY 2017-2022 minute data: trading 15:30->close in the day's direction earns ~1 bp gross per side,
  -0.04 bp/day net (t -0.05); ex-2020 negative. QQQ/IWM same. First-half-hour version significantly negative net.
- Lesson: LETF/gamma close flows are real but small and fully priced in ETF last-30-minute returns at
  retail-accessible costs; only sub-bp execution (market makers) could harvest it.

## E012 / H015 Post-earnings-announcement drift (2026-12-15)
- 54k announcements (8-K 2.02 dates) in top-1000 US stocks 2006-2022; top-vs-bottom decile of 2-day
  announcement return, held 60 days: +0.30%/month net, t 0.48; top-500 version negative.
- Lesson: like insider buying and reversal, a classic information-diffusion anomaly is gone in liquid names.
  Remaining equity anomalies (if any) live in small/illiquid stocks where costs and capacity kill them.

## E013 / H032 Cross-sectional crypto funding carry (2026-12-15)
- Top-tercile-by-funding carry, 15 Binance coins 2020-07..2022-12: 8.9%/yr vs 8.4% for the all-coin carry
  (+0.5%/yr, t 0.56); 2022 -2.1% vs T-bills +2.0%.
- Lesson: funding persistence is too short to pay for re-selection; the carry is a beta-to-leverage-demand,
  not a sortable signal. Close the crypto-carry line unless a new mechanism appears.

## E014 / H009 Russell reconstitution, index level (2026-12-15) — borderline
- Short Russell 2000 vs S&P 500 for 5 days after the June recon close: +60 bp/event net, t 2.11, but positive in
  only 60% of 35 years (bar 65%). Recon-day pressure (+35 bp, t 3.2) and 10-day reversal (+84 bp, t 2.2) are
  consistent with forced index-fund buying at the close.
- Lesson: real mechanical effect, too few independent events for a confident edge. Tracked as H037.

## E015 / H022 Volatility-managed exposure (2026-12-15)
- Managed vs unmanaged spanning alpha t >= 1.5 in only 1 of 6 assets (SPY 1.81); equal-risk portfolio alpha
  t 0.64; Sharpe 0.73 vs 0.74.
- Lesson: E003's "vol management beats buy-hold" was an equity-only, 2008/2020-driven result. Not an edge.

## E016 / H003 Overnight vs intraday returns (2026-12-15)
- SPY 1993-2022: overnight gross +3.9 bp/night vs intraday ~0; overnight-only net Sharpe 0.45 vs buy-hold 0.58
  at 1 bp per side; 2013-2022 t 1.07. QQQ/IWM overnight beat buy-hold (0.58, 0.62 vs ~0.42).
- Lesson: a real decomposition fact, but daily round trips make it a cost problem; useful only as an execution
  tilt (do buys near the close, sells near the open), not a standalone strategy.

## E017 / H020 Credit spreads lead equities (2026-12-15)
- Weekly BAA10Y change -> next-week SPY: slope t -0.70 (1993-2022), wrong sign in 2013-2022; daily HYG residual
  lead also nil (t -0.47).
- Lesson: no exploitable credit->equity diffusion lag at weekly/daily horizons with public data.

## E018 / H017 Ex-dividend effects in income ETFs (2026-12-15)
- Pre-ex run-up (close -6 -> -1): +15 bp/event net, calendar t 1.99 (bar 2.5), 2013-22 t 0.80.
- Post-ex week underperformance (-21 bp, t -3.4) is stronger but post-hoc -> H038, to be tested on a different
  ETF set.

## E019 / H038 Post-ex-dividend week underperformance, fresh ETFs (2026-12-15)
- 1,519 ex-dates in 14 new ETFs: -5 bp, t -0.83; 8 of 14 negative. E018's t -3.4 did not replicate.
- Lesson: the replication step works as intended; treat single-sample t of 3 with suspicion.

## E020-E021 / H024 Betting-against-beta in sector ETFs (2026-12-15)
- Corrected 2026-12-16: on full 1999-2022 data V1 is +0.14%/mo, t 0.38 (rejected in discovery). The earlier
  'candidate' (t 2.11) came from truncated XLP/XLU data (cache bug). Even that version was mostly a rates bet
  (alpha vs SPY+TLT t 1.44).
- Lessons: check every series' start date against its known inception; span low-beta results with bonds.

## E022 / H010 Quarter-end window dressing in sector ETFs (2026-12-15)
- Buying QTD-winner sectors into quarter end: -26 bp/event, t -1.93; reversal in first 5 days: +3 bp, t 0.15.
- Neither differs from non-quarter month ends. Stock-level quarter-start reversal (t 2.95) spun off as H039.

## E023 / H039 Quarter-start stock reversal ex-January (2026-12-15)
- Loser-minus-winner earns +2.7%/mo more in Apr/Jul/Oct than in non-quarter-start months (t 2.28), but
  trading it alone nets +1.16%/traded month with t 1.41 and a 50% hit rate. Too noisy to trade.

## E024 / H023 Real-yield momentum timing for gold (2026-12-15)
- Long/short GLD on last month's 10y TIPS yield change: +0.40%/mo, t 1.39; alpha vs gold t 1.09.
- Right sign everywhere, too weak. Contemporaneous link is not a lagged, tradable one.

## E025 / H016 Copper/gold ratio lead for Treasury yields (2026-12-15)
- Trading IEF on last month's copper/gold change: +0.07%/mo, t 0.59; ZN futures negative; yield slope t 1.11.
- Lesson: popular macro "leading indicators" are mostly coincident once lagged honestly.

## E026-E027 / H006 Cross-asset time-series momentum (2026-12-16)
- Discovery t 2.61, Sharpe 0.59; replicates on futures (t 2.27), survives 10 bp costs and crisis exclusion.
- Fails pre-registered deflated Sharpe (prob 0.12 with 105 trials). Not frozen; watchlist (strongest robust
  result of the campaign, but small).

## E028 / H008 Commodity ETF roll pressure (2026-12-16)
- Long USL / short USO over roll days 5-9: +41 bp gross, +17 bp net per event, t 0.99, 44% hit rate.
- Natural gas (UNL/UNG) negative after costs; daily window dummy t 1.88. Known, lumpy, and costly to trade.

## E029 / H027 Crypto weekend overreaction (2026-12-16)
- Fading the BTC weekend move on Monday: -22 bp gross per trade; slope of Monday on weekend return 0.00 (t 0.05).

## E030 / H028 Jobs-report-day equity premium (2026-12-16)
- SPY +12 bp more on jobs days than other days (t 1.83); strategy +11.8 bp/event, t 1.65; IWM nil.

## E031 / H029 Small-cap 1-month reversal (2026-12-16)
- Gross reversal ~+0.4%/mo in stocks ranked 1,001-3,000, but ~1%/mo of costs at 30 bp/side: net -0.60%, t -2.35.

## E032-E033 / H031 Month-end stock/bond rebalancing reversal (2026-12-16)
- Replicated on 4 fresh pairs (pooled +30 bp/event net, t 3.06). Mechanism checks pass strongly: depends on the
  sign of the month-to-date gap (t 6.4, no unconditional drift) and is larger for larger gaps (+73 vs -4 bp).
- Fails the pre-registered 10 bp/unit cost stress (t 0.57). Break-even ~11 bp/unit. Not frozen; watchlist.

## E034 / H034 Mid-month Treasury coupon reinvestment (2026-12-16)
- TLT around the 15th: +7.9 bp/day vs other days (t 1.91); absent in 1990-2002 (VUSTX t -0.50). Too small to trade.

## E035 / H013 Crypto pre-funding-hour pressure (2026-12-16)
- Hour before funding settlement, trade against funding sign: BTC +1.5 bp gross (t 1.11), ETH -0.6 bp; net negative.

## E036 / H019 Option-expiration week (2026-12-16)
- SPY expiration-week days vs others: -0.2 bp (t -0.07); QQQ and IWM also negative. No effect.

## E037 / H021 Pre-holiday effect (2026-12-16)
- 1950-92: +24 bp vs other days (t 6.8). 1993-2022 SPY: +5 bp (t 0.9). Another published anomaly that faded.

## E038 / H018 Sector ETF weekly reversal (2026-12-16)
- Long past-week loser sectors / short winners: +1.4 bp/week net (t 0.24); Vanguard replication negative.

## E039 / H040 Momentum seasonality overlay (2026-12-16)
- Skipping momentum in Jan/Apr/Jul/Oct: Sharpe 0.37 -> 0.55 (+0.18, bar 0.2). Driven by April alone; post-hoc.

## E040 / H042 VIX futures roll yield, term-structure timed (2026-12-16)
- Short VIXY when VIX < VIX3M: +44%/yr, Sharpe 0.74, but max DD -65% (bar -60%) and alpha vs SPY t 1.37
  (beta ~2). A crash-prone equity-like premium, not an inefficiency.

## E041 / H043 FX carry via currency ETFs (2026-12-16)
- Long 2 highest-rate / short 2 lowest of 6 G10 currency ETFs: -0.17%/mo (t -0.83), 2008 -25%, alpha vs SPY t -2.05.

## E042 / H050 Leveraged-ETF decay pair (2026-12-16)
- Short SSO+SDS: +1.4%/yr net at a 3% borrow fee (t 1.01), negative at 6%. Decay roughly equals borrow cost.

## E043 / H046 Last-30-minute reversal overnight (2026-12-16)
- Fade the 15:30-16:00 move to 10:00 next day: SPY +1.5 bp net (t 0.55); QQQ/IWM same sign, t 1.1/1.5.

## E044 / H048 GDX/GLD spread mean reversion (2026-12-16)
- |z| > 2 entries: 37 trades, +3.7% per trade, 76% hit, but t 1.83 and daily Sharpe 0.38. Borderline; rejected.

## E045 / H045 Stand-alone executive-change 8-Ks (2026-12-16)
- 18,432 events: day 0 -7 bp; CAR(+1,+20) +0.09% (t 0.65); short strategy -0.48%/trade net. No under-reaction.

## E046 / H044 Insider selling clusters (2026-12-16)
- 45,451 cluster events (>=3 insiders, >=$1M): event stocks +0.07%/mo vs liquidity decile; short net -0.19%/mo (t -1.51), 2013-22 -0.34%. No variant works. Insider sales carry no exploitable bad news here.

## E047 / H049 Bitcoin CME weekend gap fill (2026-12-16)
- 162 gaps >= 1% 2018-22: fading earns -0.21%/trade net (t -0.29); gaps fill 67% of the time vs 61% for any level that far away. Lesson: 'gaps fill' is a base-rate illusion.

## E048 / H051 Tax-loss January reversal in liquid losers (2026-12-16)
- 21 Januaries 2002-22, loser decile in dollar-volume deciles 2-9: -0.96% net excess (t -1.01); January minus other months +0.18% (t 0.18). Lesson: the January effect does not reach tradeable stocks.

## E049 / H057 52-week-high proximity (2026-12-17)
- Long near-high / short far-from-high, liquid stocks 2001-22: +0.12%/mo net (t 0.27); momentum-neutral version negative (t -1.49); 6-month hold t 1.29. Lesson: the 52-week-high effect is mostly momentum and shares its crashes.

## E050 / H053 Dividend initiations drift (2026-12-20)
- 196 initiations in liquid stocks 2006-21, bought after the ex-date: 12-month excess -0.09%/mo vs SPY (t -0.29), -0.23%/mo vs equal-weight peers. Lesson: the 1990s initiation drift is gone in large liquid stocks.

## E051 / H052 Earnings release timing (2026-12-21)
- After-close releases: PEAD L/S +0.84% per 60 days (t 1.18). The after-minus-before gap is t 2.32 but comes from pre-market releases reversing (t -1.78), which was not hypothesised. Logged as H059 (fresh cross-section only).

## E052 / H059 Pre-market earnings reversal, fresh cross-section (2026-12-22)
- Ranks 1,001-2,000, 4,984 events in portfolios: reversal -0.13% per 60 days (t -0.12); after-close control reversed more. Lesson: E051's post-hoc pattern was noise; fresh-sample replication caught it.

## E053 / H055 Binance new-listing fade (2026-12-23)
- 235 listings 2019-22: median coin -25% vs BTC in 30 days, but the mean short nets +0.9% (t 0.09) because a few listings explode; 2021-22 listings lose 9.6% per short. Lesson: a high hit rate is worthless when the losing tail is unbounded.

## E054 / H058 Net share issuance (2026-12-24)
- Long buybacks / short issuers 2011-22: +0.13%/mo net (t 0.50); issuers did not underperform; buyback-only long t 1.74, fading after 2016. Lesson: the classic issuance anomaly is weak in liquid stocks post-2010.

## E055 / H060 Asset growth (2026-12-25)
- 2011-22 low-minus-high asset growth: +0.25%/mo net (t 0.79); fast growers did not underperform; low-growth long leg +0.26%/mo (t 1.76), mirroring E054's buyback leg. Lesson: investment/issuance anomalies live only on the long side in liquid stocks, and weakly.

## E056 / H061 Accruals (2026-12-26)
- 2010-22 low-minus-high accruals: -0.19%/mo net (t -1.06); high-accrual firms beat peers (short leg t -2.39). Lesson: the Sloan accruals effect is gone in liquid stocks.

## E057 / H062 Gross profitability (2026-12-27)
- 2010-22 high-minus-low GP/assets: +0.37%/mo net (t 1.29), cheap to trade but noisy; absent in the top 500 names. Lesson: right sign, not enough evidence over 12 years.

## E058 / H063 Cash-flow yield value (2026-12-28)
- 2010-22 high-minus-low CFO/market cap: +0.05%/mo net (t 0.12); gross +0.32% eaten by high turnover; negative in the top 500. Lesson: value did not pay in liquid stocks over 2010-22.

## E059 / H064 Quality composite (2026-12-29)
- Issuance + asset growth + GP/A ranks, 2011-22: +0.39%/mo net (t 1.38) against a raised bar of 2.5; long-only t 1.97. Lesson: combining weak signals improves the Sharpe a bit but cannot rescue them; the fundamentals line is closed.

## E060 / H065 Country ETF momentum (2026-12-30)
- 20 country ETFs 1997-2022, top-4 minus bottom-4 by 12-1 return: -0.39%/mo net (t -1.29); every lookback negative, worst after 2010. Lesson: country momentum is not there in investable ETFs.

## E061 / H066 Crypto weekly cross-sectional momentum (2026-12-31)
- ~40 liquid Binance coins 2018-22, top minus bottom quintile by 4-week return: -0.64%/week net (t -0.74), weeks as bad as -53%. Lesson: no cross-sectional momentum premium among liquid coins after costs.

## E062 / H069 Yield-curve slope duration timing (2027-01-01)
- 1987-2022: slope predicts next-month long-bond excess returns (t 2.05, positive in all sub-samples), but switching bonds/T-bills on it gives Sharpe 0.35 vs 0.35 buy-and-hold. Lesson: a statistically real predictor can still have no trading value.

## E063 / H067 Weekly reversal in large caps (2027-01-02)
- Top-500 stocks 2006-22, long last week's losers / short winners: +22 bp/week gross but turnover 3.5 -> +4.5 bp net (t 0.40); negative after 2013; skip-a-day kills it. Lesson: weekly reversal in large caps is too small for its turnover.
