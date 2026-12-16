# EF-013 Small-Cap Relative Weakness Reversal — final report

Date 2026-12-16. Branch `claude/ef-013` of alpha-lab. Data through 2026-12-15. All numbers come from scripts in
`EF-013/scripts/`; estimates are labelled. Costs are 10 bp round trip unless stated.

## Verdict
**EF-013 V1.0 has no reliable edge. The research branch is terminated for V1.0.** The 2025-26 results reproduce
exactly, but over 2000-2024 the same rule earned −0.013% per trade (n 416, t −0.14), lost money in the locked
2019-2024 holdout (−0.19%, t −1.43) and does not work on any other small-cap ETF. The 2025-26 stretch is the best
two-year run in the 27-year history, and even it is not statistically significant (t 1.46).

The only thing that survives in weakened form is **C1, "joint stress"**: buy IWM at the next open only when IWM
lags SPY by ≥1% *and* SPY itself fell ≥1%. It is positive in every period (2000-2024: +0.58%/trade, n 119, t 2.44)
but failed its holdout tests (2019-2024: +0.19%, t 0.65, deflated Sharpe 0.09). It is a crash-day market bounce,
not a small-cap relative reversal. Status: PROMISING (weak), forward paper-tracking only.

## Answers to the 14 questions
1. **Does the original strategy genuinely work?** No. Net expectancy 2000-2026 is +0.023%/trade (CI95 −0.15% to
   +0.19%), profit factor 1.03, max drawdown −29%. Excluding the three best trades it is negative.
2. **Can its results be reproduced?** Yes, exactly, from Yahoo and from Massive: 2025 18 trades +0.6917%, 2026
   17 trades +0.2120%, payoff 1.95, PF 1.73, max DD 2.39%, 2025-04-09 +9.72%. This requires raw (not dividend-
   adjusted) closes; dividend-adjusted closes swap one trade per year (ex-dividend artefacts). The original
   Unusual Whales report itself was not available to this session.
3. **What explains the apparent inefficiency?** Mostly the market, not small caps. Relative weakness carries no
   information beyond SPY's own move (regression t −0.2); long IWM / short SPY loses (DEV t −1.86); the rule beats
   random days only because it picks market down days, and it does not beat random SPY-down days (placebo p 0.37).
   When there is a payoff, it fits the documented liquidity-provision premium that rises with VIX during forced
   selling (Nagel 2012; Brunnermeier & Pedersen 2009). See MECHANISM_ANALYSIS.md.
4. **Has it persisted across decades?** No. Positive in 2008-2012 (rolling 5-year +0.29%), negative 2016-2024
   (−0.09% to −0.20%), up again in 2025-26. Regimes: worked in the 2009-11 recovery (+0.55%), failed in the COVID
   crash (−0.64%), 2022 (−0.79%) and the 2013-14 calm bull (−0.48%).
5. **Strengthening, weakening or disappearing?** Not a stable effect to trend; it is regime-dependent noise around
   zero, with 2025-26 a favourable patch.
6. **What distinguishes winners from losers?** Before entry, almost nothing reliable. Exceptional winners and
   catastrophic losers share the same setup (VIX ~32-44, IWM 20-34% below its high). Of 42 pre-entry features,
   15 looked useful on 2000-2012; only 2 held up out of sample (opening gap on the signal day and same-day credit
   worsening), about what chance predicts.
7. **Can catastrophic losses be cut while keeping exceptional winners?** No. Stops (fixed, ATR, true minute-path)
   all lower expectancy; no pre-entry filter kept winners and cut losers out of sample.
8. **Strongest entry and exit?** None beats the baseline open→close. Later entries (09:35 to 15:00) are −0.08% to
   +0.03%; early exits are worse (the first hour after the open is weak, −0.15% to −0.19%); entering at the
   signal-day close (MOC) or holding 3-10 days adds overnight and drawdown risk without a significant gain.
9. **Does market-neutral execution help?** No, it makes it worse. All pair versions are flat or negative, which is
   the direct proof that the "relative reversal" does not exist.
10. **Strongest independently validated configuration?** None passed the pre-registered validation. The best
    unvalidated rule is C1 (EF013-V2.0-C1).
11. **How often does it trade?** V1.0: ~17 a year (7 in calm 2013-18, 25-40 in 2020-21). C1: ~5 a year, mostly in
    crises (2008: 20, 2020: 14, 2013-18: 8 in six years).
12. **Realistic earnings at different capital levels?** (estimates, results/X01_capital.md; realistic all-in cost is
    ~2.5-5 bp round trip at IBKR-type pricing, so 10 bp is conservative) Using 2000-2024 averages: V1.0 about
    C$60 / C$220 / C$480 / C$1,000 a year on C$10k / 25k / 50k / 100k, i.e. ~1% a year, with a −29% drawdown,
    statistically indistinguishable from zero. C1 about C$350 / C$920 / C$1,860 / C$3,730 a year on the same
    capital, but almost all in crisis years; most years it trades 0-3 times. A bank FX conversion per trade would
    turn every variant negative.
13. **Greatest remaining risks?** (a) Outlier dependence: a handful of crisis days drive all results.
    (b) Gap and intraday tail: worst single trade −7.7% unlevered, −19.7% in TNA. (c) Data limits: no second
    pre-2017 source (EODHD key rejected, Stooq empty); early Yahoo opens are stale in 2001-02; no official auction
    prices; options positioning, ETF flows, short interest and FOMC/CPI calendars BLOCKED. (d) Multiple testing:
    ~110 variants were examined; C1's deflated Sharpe is 0.09. (e) Protocol: C1's holdout look used a declared
    amendment (VAL had only 8 trades), and HOLD was not fully blind for a V1.0 subset.
14. **Further research, paper trading or abandonment?** **Abandon V1.0.** Keep C1 only as a passive forward
    paper log (scripts/forward_track.py, rules in forward_tracking/README.md); do not allocate capital. If the
    team wants a crash-day bounce strategy, research it directly on SPY/ES across markets with options and
    flow data, rather than as a small-cap relative trade.

## Leaderboard (top of each block; full list in results/LEADERBOARD.md, every variant in EXPERIMENT_LEDGER.csv)
| Rank | ID | Rule | Sample | Net/trade | t | Status |
|---|---|---|---|---|---|---|
| 1 | C1 | rel ≤ −1% & SPY ≤ −1% | 2000-24 n 119 | +0.58% | 2.44 | PROMISING (weak); failed holdout |
| — | C1 | same, HOLD 2019-24 only | n 35 | +0.19% | 0.65 | FAIL |
| 2 | K10/C2 | C1 & VIX ≥ 25 | DEV n 58 | +1.15% | 2.61 | Untestable on VAL (n 0) |
| 3 | K08 | C1 & close in bottom 20% of range | DEV n 66 | +0.85% | 2.35 | Not frozen (redundant with C1) |
| 4 | F10 | V1.0, hold 10 days | DEV n 116 | +0.87% | 1.72 | INCONCLUSIVE; DD −45% |
| 5 | D03 | V1.0 & close near low | DEV n 139 | +0.34% | 1.71 | INCONCLUSIVE |
| 6 | C03 | V1.0 & SPY down day | DEV n 132 | +0.37% | 1.68 | INCONCLUSIVE |
| 7 | A10 | relative z-score ≤ −2 | DEV n 75 | +0.37% | 1.52 | INCONCLUSIVE |
| … | V1.0 | baseline | 2000-24 n 416 | −0.01% | −0.14 | REJECTED |
| last | I02 | beta-neutral pair | DEV n 216 | −0.14% | −2.03 | REJECTED |

## Experiment count and protocol
Partitions fixed before any historical outcome: DEV 2000-12, VAL 2013-18, HOLD 2019-24, EXPOSED 2025-26, FWD
from 2026-12-16 (HYPOTHESES.md, commit on branch before results). 79 DEV variants, 2 frozen candidates, 1 VAL
look, 1 HOLD look (amendment A1, declared before the look), 11 intraday timing variants, 8 alternative
instruments, plus audits, regime, placebo, leave-one-year-out, outlier, volatility and capital studies — about
110 tested configurations, all logged. Failures: rejected/REJECTED.md.

## Files
BASELINE_V1.0.md · HYPOTHESES.md · EXPERIMENT_LEDGER.csv · TRADE_JOURNAL.csv (all 451 V1.0 trades, pre-entry
features, outcome category) · DATA_MANIFEST.md · DATA_QUALITY_REPORT.md · LITERATURE_REVIEW.md ·
MECHANISM_ANALYSIS.md · results/ (R01 reproduction, R02 robustness, E01 intraday, W01 winners/losers, K11, X01,
C1_summary, LEADERBOARD) · validated/ (frozen candidates, holdout log) · forward_tracking/ · CHECKPOINT.md.
No figures were produced; all results are tables.
