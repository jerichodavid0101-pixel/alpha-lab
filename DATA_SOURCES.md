# Data sources

| Source | Access | Use | Caveats | Alternate |
|---|---|---|---|---|
| Yahoo chart API (query1/query2.finance.yahoo.com) | free, no key; `lab.data.yahoo` | daily OHLCV, adj close, ETFs, indices (^VIX, ^VIX3M), futures (=F), FX | adjclose back-adjusted with later dividends (ok for returns); delisted names missing (survivorship); no crumb host allowed, chart API works without it | Stooq |
| Stooq (stooq.com) | free CSV | daily OHLCV | intermittent empty responses from cloud | Yahoo |
| FRED (fred.stlouisfed.org) | free CSV, `lab.data.fred` | yields, spreads, macro | latest vintage only (not point-in-time for revised series) | — |
| Kenneth French library | free zip, `lab.data.french` | factor returns, portfolios | academic construction, not directly tradeable | — |
| SEC EDGAR (www.sec.gov, data.sec.gov) | free JSON, `lab.data.sec_json` | filings, Form 4, 8-K dates, XBRL facts | 10 req/s limit; needs descriptive User-Agent | — |
| Binance public data (data.binance.vision, api.binance.com) | free | crypto klines, funding rates, agg trades | venue-specific; US persons cannot trade Binance.com (execution caveat) | — |
| EODHD (eodhd.com) | Jericho's paid sub; env `EODHD_API_KEY`; `lab.data.eodhd_eod/eodhd_json` | EOD incl. delisted tickers, fundamentals, earnings, splits/dividends | quota per plan; check before bulk pulls | Yahoo |
| Massive, formerly Polygon (api.massive.com, api.polygon.io) | Jericho's paid sub; env `MASSIVE_API_KEY`; `lab.data.massive_aggs` | intraday/minute bars, trades/quotes depending on plan | plan: minute history from ~2017 (earlier dates 403) | Yahoo 60m |

Built dataset: data/panels/us_monthly.parquet (EODHD month-end bulk, US common stocks incl. delisted, 2000-2022;
month-end-day close/adjclose/volume). EODHD plan has EOD, bulk, delisted lists; NOT earnings calendar or fundamentals.

Built dataset: data/panels/insider_purchases_2006_2022.parquet (SEC DERA insider datasets, Form 4 code P rows,
filing date, issuer CIK/ticker, owner CIK/relationship, value).

Built dataset: data/panels/earnings_8k202.parquet (SEC 8-K filings with item 2.02: form, filing date, acceptance
time, cik, ticker; 3,773 CIKs of top-1000 panel names, incl. delisted).

If a key is missing, log it under STATE.md Blockers and use free sources. Never write keys anywhere.

Not reachable (not on allowlist): federalreserve.gov, treasurydirect.gov, cboe.com, nasdaq.com, kraken.
- (Retracted 2026-12-16) An earlier note said Yahoo XLP/XLU start in 2002. Wrong: a loader cache bug truncated them. They start 1998-12-22 like the other SPDRs.
- Loader fix 2026-12-16: lab.data.yahoo() caches full history and slices by start. Before, the first caller's start was cached for 20h, so later calls asking for earlier data got a shorter series. Audit of all Yahoo experiments in results/AUDIT_2026-12-16.md.
