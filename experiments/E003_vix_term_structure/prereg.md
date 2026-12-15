# E003: VIX term-structure regime timing   (hypothesis H004)
Registered: 2026-12-15T01:15Z, before any results were computed.

## Hypothesis and mechanism
When the VIX futures/index curve is in backwardation (spot VIX above 3-month VIX), dealers and
leveraged investors are de-risking; realized equity returns are poor relative to risk, and volatility
clusters. Being out of equities in backwardation should improve risk-adjusted returns beyond what a
plain volatility-managed rule delivers.

## Data
Yahoo: ^VIX, ^VIX3M (CBOE 3-month VIX, formerly VXV), SPY adjclose. Sample: first common date
(expected ~2007-12) .. 2022-12-31.

## Rules
R_t = VIX_t / VIX3M_t at close t. Weight in SPY for day t+1 decided at close t (evaluator shifts).
Cash earns 0 (conservative).

## Variants (n_variants = 4)
- V1 (primary): w = 1 if R < 1.0 else 0.
- V2: threshold 0.9.  V3: threshold 1.1.
- V4: continuous w = clip((1.1 - R) / 0.2, 0, 1).

## Benchmarks
Buy-and-hold SPY; volatility-managed SPY w = min(1, 0.15 / realized 21d vol annualised) (same max
leverage).

## Costs and execution
Index values at close are known only at ~16:15 ET; MOC cut-off is 15:50. Primary assumes trading at the
close of t (slight idealisation); delayed sensitivity trades at close of t+1. 2 bps per unit turnover;
stress 5 bps.

## Primary metric
Alpha of V1 net returns regressed on SPY returns (NW t), Sharpe vs buy-hold, spanning alpha vs
[SPY, vol-managed].

## Rejection criteria (any one rejects H004)
1. V1 alpha vs SPY NW t < 2.0.
2. 2015-2022 alpha negative or t < 1.0.
3. Spanning alpha of V1 on [SPY, vol-managed] t < 1.5 (it's just vol timing).
4. Delayed (t+1) execution alpha negative.
5. Break-even cost < 10 bps per unit turnover.
Also reported: results excluding 2008 and 2020 (crash dependence).

## Planned robustness follow-up if it passes
Apply to QQQ, IWM, EFA; use VIX futures curve if obtainable; holdout look once frozen.
