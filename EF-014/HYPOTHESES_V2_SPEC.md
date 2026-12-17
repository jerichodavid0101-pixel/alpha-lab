# EF-014 batch v2: SEC insider-trade and filing mosaics (registered 2026-12-17 05:10 UTC, before any SEC data was downloaded)

Data: SEC Insider Transactions Data Sets (Forms 3/4/5) and Financial Statement Data Sets (XBRL num/sub), quarterly
zips 2017Q1+, via `scripts/fetch_sec.py`. Issuer mapped to ticker by ISSUERTRADINGSYMBOL, cross-checked with CIK from the
Massive ticker reference. Known date = FILING_DATE (insider) / `filed` (FSDS). A signal fires after the close of the first
trading day on or after the known date. All v1 rules apply (base universe, entry next open, costs, excess vs EW universe,
de-dup, purge). Open-market purchase = TRANS_CODE 'P' and acquired; sale = 'S' and disposed; value = shares x price.

Testing: DEV 2018-2021 then VAL 2022-2023 only. HOLD is never used for v2. Multiple testing: Bonferroni over this
batch on DEV (one-sided p <= 0.10/12 = 0.0083, n >= 100, mean net excess > 0), then VAL mean > 0 and Holm p < 0.05 among
DEV survivors. Survivors -> status CANDIDATE, forward tracked; everything else -> INCONCLUSIVE (right sign) tracked only if
DEV p < 0.10, else RETIRED. Implementation goes in `scripts/hypotheses_v2.py` and must match this text; any deviation is a new version.

| ID | Name | Dir | Hold | Conditions |
|---|---|---|---|---|
| H51.v1 | Insider cluster buy into weakness | long | 20d | >=3 distinct insiders with open-market purchases filed in the last 10 trading days; 60d return <= -15% |
| H52.v1 | CEO/CFO buys the dip | long | 20d | officer whose title contains CEO, CFO, Chief Executive or Chief Financial files a purchase >= $250k today; 20d return <= -10% |
| H53.v1 | Insider buy vs crowded short | long | 20d | any insider purchase >= $100k filed today; days-to-cover >= 5 |
| H54.v1 | Insider buy at the 52w low | long | 20d | insider purchases totalling >= $50k filed in last 5 days; close within 5% of 52w low; volume >= 1.5x normal today |
| H55.v1 | First insider buy in 2 years | long | 20d | first open-market purchase by any insider of the issuer in >= 2 years of data (needs data from 2017, so from 2019 on); close > 50d average |
| H56.v1 | Insider cluster selling into a spike | short | 20d | >=3 distinct insiders each selling >= $250k filed in last 10 days; 60d return >= +40%; RSI(2) > 90 |
| H57.v1 | Revenue acceleration breakout | long | 20d | 10-Q/10-K filed in last 5 days with YoY revenue growth >= 30% and above the prior filing's YoY growth; new 52w closing high or 5d return >= +5% |
| H58.v1 | Profit turn | long | 20d | filing in last 5 days shows positive quarterly net income after >= 4 straight negative quarters; gap today >= 0 |
| H59.v1 | Dilution shock | short | 20d | filing in last 5 days shows shares outstanding (dei) up >= 20% vs ~1y earlier; close < 200d average |
| H60.v1 | Late filer | short | 20d | NT 10-K or NT 10-Q filed today |
| H61.v1 | Insider buy in an oversold dividend payer | long | 20d | any insider purchase filed in last 10 days; pays a regular dividend; 20d return <= -10% |
| H62.v1 | Insider buys after a crash gap | long | 20d | gap <= -8% in the last 5 days; insider purchase >= $100k filed after that gap day |
