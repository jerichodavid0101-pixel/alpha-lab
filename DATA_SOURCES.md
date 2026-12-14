# Data sources

| Source | Access | Use | Caveats | Alternate |
|---|---|---|---|---|
| Yahoo chart API (query1/query2.finance.yahoo.com) | free, no key; `lab.data.yahoo` | daily OHLCV, adj close, ETFs, indices (^VIX, ^VIX3M), futures (=F), FX | adjclose back-adjusted with later dividends (ok for returns); delisted names missing (survivorship); no crumb host allowed, chart API works without it | Stooq |
| Stooq (stooq.com) | free CSV | daily OHLCV | intermittent empty responses from cloud | Yahoo |
| FRED (fred.stlouisfed.org) | free CSV, `lab.data.fred` | yields, spreads, macro | latest vintage only (not point-in-time for revised series) | — |
| Kenneth French library | free zip, `lab.data.french` | factor returns, portfolios | academic construction, not directly tradeable | — |
| SEC EDGAR (www.sec.gov, data.sec.gov) | free JSON, `lab.data.sec_json` | filings, Form 4, 8-K dates, XBRL facts | 10 req/s limit; needs descriptive User-Agent | — |
| Binance public data (data.binance.vision, api.binance.com) | free | crypto klines, funding rates, agg trades | venue-specific; US persons cannot trade Binance.com (execution caveat) | — |

Not reachable (not on allowlist): federalreserve.gov, treasurydirect.gov, cboe.com, nasdaq.com, kraken.
