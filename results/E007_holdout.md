# S002 holdout look (2023-01 .. 2026-11), single look, rules frozen in SURVIVORS.md

| Implementation | Window minus other (bp/day) | NW t | Net CAGR (cash otherwise) | Sharpe | Max DD | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| S002a TLT | +5.4 | 0.80 | +1.1% | 0.25 | -9.0% | +1.9% | +4.5% | +3.5% | -5.4% |
| S002b ZN futures (ex-roll months) | +0.3 | 0.10 | -0.4% | -0.23 | -2.7% | -2.1% | +0.8% | +0.7% | -0.9% |

Raw: results/E007_holdout.json.

**Verdict: not confirmed out of sample.** The TLT version kept a positive sign (about 40% of the discovery
effect) but is not significant, and the futures version shows nothing. The holdout has limited power
(~141 window days; the discovery effect would have been expected to show t ~1.5), so this is "weak or gone",
not proof of absence. Status: **failed holdout**; listed as a low-conviction paper-trading watchlist item only,
because it costs nothing to keep tracking live and has a plausible structural mechanism.
