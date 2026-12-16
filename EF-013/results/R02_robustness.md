## Regimes (baseline V1.0, net 10bp)
| Dot-com bust 2000-06..2002-10 | n 57 | mean +0.053% | win 47% | sum +3.0% |
| Mid-2000s bull 2003-2007 | n 55 | mean -0.092% | win 53% | sum -5.1% |
| GFC 2007-10..2009-03 | n 56 | mean +0.077% | win 50% | sum +4.3% |
| Recovery 2009-03..2011-04 | n 33 | mean +0.547% | win 70% | sum +18.0% |
| Euro crisis 2011-05..2012-12 | n 18 | mean +0.200% | win 56% | sum +3.6% |
| Calm bull 2013-2014 | n 13 | mean -0.481% | win 31% | sum -6.3% |
| 2015-16 turbulence | n 6 | mean +0.185% | win 67% | sum +1.1% |
| 2018 tightening | n 9 | mean +0.076% | win 56% | sum +0.7% |
| COVID crash 2020-02..03 | n 10 | mean -0.635% | win 40% | sum -6.3% |
| COVID recovery 2020-03..2021-12 | n 69 | mean -0.060% | win 51% | sum -4.1% |
| 2022 rate shock | n 15 | mean -0.788% | win 33% | sum -11.8% |
| 2023-2024 | n 54 | mean -0.133% | win 44% | sum -7.2% |
| 2025-2026 (exposed) | n 35 | mean +0.459% | win 57% | sum +16.1% |
| VIX<15 | n 74 | mean -0.105% | t -1.03 |
| VIX 15-20 | n 110 | mean -0.161% | t -1.48 |
| VIX 20-30 | n 133 | mean +0.034% | t 0.27 |
| VIX>=30 | n 134 | mean +0.235% | t 0.87 |
## Rolling 5-year mean net (decay check)
2000-2004: n 86 mean +0.022%
2002-2006: n 75 mean +0.050%
2004-2008: n 86 mean -0.008%
2006-2010: n 104 mean +0.193%
2008-2012: n 104 mean +0.292%
2010-2014: n 47 mean +0.132%
2012-2016: n 29 mean -0.035%
2014-2018: n 38 mean -0.017%
2016-2020: n 68 mean -0.091%
2018-2022: n 108 mean -0.191%
2020-2024: n 148 mean -0.199%
2022-2026: n 104 mean -0.028%
## Leave-one-year-out (2000-2026 pooled mean when each year removed): min/max
full +0.023%, LOYO min -0.004% (drop 2025), max +0.055% (drop 2020)
## Outliers
drop top 1: +0.001% | drop worst 1: +0.041%
drop top 3: -0.038% | drop worst 3: +0.071%
drop top 5: -0.072% | drop worst 5: +0.098%
drop top 10: -0.136% | drop worst 10: +0.152%
## Placebo: 5000 random draws of the same number of days from 2000-2026 (IWM o->c, 10bp)
baseline +0.023% vs placebo mean -0.111%, placebo 95th pct -0.013%, p(placebo>=baseline) 0.012
placebo restricted to SPY<=-1% days: mean -0.005% ; p(>=baseline) 0.367
## Full-sample metrics 2000-2026
{'n': 451, 'win': 0.51663, 'mean': 0.00023, 'median': 0.00029, 'avg_win': 0.01342, 'avg_loss': -0.01386, 'payoff': 0.96822, 'pf': 1.03484, 'maxdd': -0.29156, 'max_consec_loss': 6, 't': 0.24867, 'sharpe_trade': 0.01171, 'sortino_trade': 0.01742, 'worst': -0.07737, 'best': 0.0995, 'es5': -0.04409, 'total_compound': 0.01652, 'trades_per_year': 16.98574, 'ann_return': 0.00062, 'sharpe_ann_daily': 0.01253}
block-bootstrap (block 5 trades) 95% CI of mean: (np.float64(-0.145), np.float64(0.191))
MFE mean +1.29%  MAE mean -1.35%  MAE 5th pct -4.12%
## Cost grid 2000-2026 (mean net per trade)
1bp +0.113% | 5bp +0.073% | 10bp +0.023% | 20bp -0.077% | 30bp -0.177% | 50bp -0.377%
## Family H: same fixed V1.0 rule on other small/mid-cap instruments vs SPY (full history of each, net 10bp)
| IJR | 2000-05-30 | n 376 pre-2025 mean -0.011% t -0.11 | 2025-26 n 27 mean +0.065% |
| VTWO | 2010-10-21 | n 232 pre-2025 mean -0.124% t -1.22 | 2025-26 n 35 mean +0.450% |
| VB | 2004-02-04 | n 219 pre-2025 mean -0.199% t -1.38 | 2025-26 n 18 mean +0.297% |
| SCHA | 2009-11-04 | n 174 pre-2025 mean -0.072% t -0.55 | 2025-26 n 35 mean +0.260% |
| MDY | 1995-05-31 | n 284 pre-2025 mean -0.071% t -0.62 | 2025-26 n 20 mean -0.379% |
| IWN | 2000-08-21 | n 444 pre-2025 mean -0.055% t -0.58 | 2025-26 n 31 mean -0.242% |
| IWO | 2000-08-01 | n 548 pre-2025 mean -0.126% t -1.55 | 2025-26 n 53 mean +0.389% |
| ^RUT | 1990-01-31 | n 546 pre-2025 mean -0.041% t -0.44 | 2025-26 n 33 mean +0.521% |
| TNA | 2008-11-20 | n 1375 pre-2025 mean -0.107% t -1.00 | 2025-26 n 174 mean +0.318% |
| URTY | 2010-02-23 | n 1245 pre-2025 mean -0.159% t -1.50 | 2025-26 n 177 mean +0.331% |
Note: TNA/URTY are 3x/3x... (TNA 3x, URTY 3x) Russell 2000; signal computed on their own returns vs SPY, so the 1% threshold is not comparable; see H-lev below.
## H-lev: IWM signal, trade TNA o->c (2008-11-19+): n 300, IWM mean +0.181%, TNA mean +0.467% (ratio 2.59x), TNA net 10bp +0.367%, worst TNA -19.7%
   intraday TNA/IWM beta (regression of TNA o->c on IWM o->c, signal days): 3.01
