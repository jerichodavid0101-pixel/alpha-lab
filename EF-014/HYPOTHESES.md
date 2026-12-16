# EF-014 hypothesis registry v1 (frozen 2026-12-16 before outcomes)
Source: `scripts/hypotheses.py`, sha256 540b3eb1206c4d50. Conditions are the code; text is a summary.

| ID | Name | Family | Dir | Hold | Mechanism |
|---|---|---|---|---|---|
| H01.v1 | Gap-and-go above 200d | A event drift | long | 20d | Large up-gap on 5x volume that closes near the high, in a long-term uptrend: under-reaction / post-event drift |
| H02.v1 | Event gap into new 52w high | A event drift | long | 20d | News gap that also prints a 52-week closing high; no overhead supply, attention + anchoring |
| H03.v1 | Gap-down recovered in uptrend | A event drift | long | 5d | Big gap down on volume in an uptrend that recovers intraday: sellers absorbed, overreaction |
| H04.v1 | Failed gap-up after run (short) | A event drift | short | 5d | Up-gap after +30% run that closes at the low: buyers exhausted |
| H05.v1 | Breakdown gap below 200d (short) | A event drift | short | 20d | Gap down on volume, close at low, below 200d: negative post-event drift |
| H06.v1 | Event follow-through day 2 | A event drift | long | 20d | Day after an up-event, stock rises again on 2x volume: confirmation of new information |
| H07.v1 | Quiet hold after up-event | A event drift | long | 20d | 5 days after an up-event, volatility collapses while price holds above the event-day open: accumulation |
| H08.v1 | Oversold in uptrend, calm market | B reversal | long | 5d | Sharp 5d drop in a stock still above 200d, on volume, while the market is calm: liquidity-driven overreaction |
| H09.v1 | Washout reversal candle | B reversal | long | 5d | -30% month then a wide-range day closing at the high on volume: capitulation low |
| H10.v1 | Idiosyncratic crash on green market | B reversal | long | 5d | Liquid stock -15% on 5x volume while SPY is up: forced selling, overreaction |
| H11.v1 | 7 down days + hammer | B reversal | long | 5d | Seven straight down closes then a close near the high on volume: seller exhaustion |
| H12.v1 | Panic day, fallen leader | B reversal | long | 5d | Market panic (SPY -2%, VIX 25+) knocks a stock that was near its high down 6%+: indiscriminate de-risking |
| H13.v1 | Squeeze ignition | D short interest | long | 5d | High days-to-cover beaten-down stock jumps 15% in a week on volume: forced covering continues |
| H14.v1 | Crowded-short capitulation | D short interest | long | 5d | Heavily shorted stock, -25% month, extreme RSI, closing strong: shorts take profits |
| H15.v1 | Compression breakout to highs | C breakout | long | 20d | Volatility contraction then +5% day on volume within 2% of 52w high: range expansion trend start |
| H16.v1 | NR7 then 52w high close | C breakout | long | 20d | Narrowest range in 7 days followed by a 52w closing high on volume, 50d>200d |
| H17.v1 | Leader low-volume pullback | C breakout | long | 20d | +50% 1y leader pulls back 4-10% in a week on light volume, still above 50d: healthy dip |
| H18.v1 | Long-base breakout | C breakout | long | 20d | Six-month base (range <=35%) broken to the upside on 3x volume |
| H19.v1 | Quiet block accumulation | H microstructure | long | 20d | Average trade size 3x normal on 2x volume with a small price change, above 50d: institutional accumulation |
| H20.v1 | Strength on a red day | C breakout | long | 20d | SPY -1% but the stock +4% closing at the high on volume near 52w high: relative strength leader |
| H21.v1 | Breadth thrust leader | C breakout | long | 20d | Market breadth jumps from <30% to >55% above 50d within 10 days; stock prints 52w high |
| H22.v1 | Golden cross with thrust | C breakout | long | 20d | 50d crosses above 200d within 3 days, 2x volume, +10% month |
| H23.v1 | Shorts pressing a new high | D short interest | long | 20d | Short interest up 30%+ while stock makes a 52w high on volume: shorts offside, future covering |
| H24.v1 | Covering exhausted (short) | D short interest | short | 5d | Short interest fell 30%+ after a +40% month, RSI>95: squeeze fuel spent |
| H25.v1 | Coiled short pile breakout | D short interest | long | 5d | 10+ days-to-cover, compressed volatility, +5% day on 3x volume |
| H26.v1 | Crowded short breaking down (short) | D short interest | short | 20d | 8+ days-to-cover, below 200d, gaps down on volume: informed shorts right |
| H27.v1 | Dividend hike in uptrend | E corporate action | long | 20d | Regular dividend raised 15%+ (declaration day) while above 200d and no news gap: management confidence signal |
| H28.v1 | Dividend initiation | E corporate action | long | 20d | First regular dividend in 2+ years of data, liquid name: signaling theory (Michaely et al.) |
| H29.v1 | Special dividend declared | E corporate action | long | 20d | Special cash dividend declared: excess cash return, positive signal |
| H30.v1 | Dividend cut in downtrend (short) | E corporate action | short | 20d | Regular dividend cut 25%+ below 200d: distress drift |
| H31.v1 | Post reverse-split decay (short) | E corporate action | short | 20d | Reverse split in last 5 days after -20% month: distressed issuer, dilution follows |
| H32.v1 | Forward split momentum | E corporate action | long | 20d | Forward split executed in last 3 days, +50% 1y: post-split drift (Ikenberry) |
| H33.v1 | Month-end oversold quality | F calendar | long | 5d | Last day of month, -8% week, above 200d, liquid: turn-of-month inflows lift dumped names |
| H34.v1 | Monday double-down reversal | F calendar | long | 5d | Friday -3% then Monday -6% in an uptrend: weekend-news overreaction |
| H35.v1 | Tax-loss rebound | F calendar | long | 20d | Late December, -40% 1y loser that has stabilised (5d >=0): tax-loss selling ends (January effect) |
| H36.v1 | Quarter-end dumped losers | F calendar | long | 5d | Last 3 days of quarter, -25% quarter, sold on volume: window-dressing pressure reverses |
| H37.v1 | VIX spike, high-beta laggard | G vol regime | long | 5d | VIX +40% in a week and >=22, top-decile volatility stock down 12%+ in 5d: risk-off overshoot |
| H38.v1 | Calm-market idiosyncratic surge | G vol regime | long | 20d | VIX<=15, stock +7% intraday (not a gap) on 4x volume: stock-specific information in a quiet tape |
| H39.v1 | Up-streak against a down market | G vol regime | long | 20d | SPY down 5 days running while the stock is up 5 days running on rising volume |
| H40.v1 | Close far above VWAP | H microstructure | long | 5d | Closes 4%+ above VWAP at the high on volume: late-day aggressive buying, continuation |
| H41.v1 | Late liquidation in uptrend | H microstructure | long | 5d | Closes 4%+ below VWAP at the low on volume while above 200d: forced late selling reverses |
| H42.v1 | Wide-range doji at 52w low | H microstructure | long | 20d | 3x ATR range day with tiny body at a 52w low on volume: selling climax |
| H43.v1 | Blow-off exhaustion (short) | H microstructure | short | 5d | +60% month, gaps up then closes weak on 4x volume: blow-off top |
| H44.v1 | Crosses $5 on volume | H microstructure | long | 20d | Raw price crosses above $5 for the first time in 120 days on 3x volume: becomes eligible for institutional/margin mandates |
| H45.v1 | Sustained attention shift | H microstructure | long | 20d | 5d dollar volume 5x the 60d norm, +20% month, above 50d, without a single huge gap: sustained discovery |
| H46.v1 | Low-vol stealth high | H microstructure | long | 20d | Bottom-20% volatility stock makes a 52w closing high on 2x volume: low-vol anomaly + momentum |
| H47.v1 | Overnight gap down, intraday reclaim | H microstructure | long | 5d | Gaps down 3%+ but closes green on volume above 50d: overnight sellers wrong |
| H48.v1 | Three-day accumulation | H microstructure | long | 20d | Three consecutive up days each on 2x volume closing in the top 30% of range, total gain <=12% |
| H49.v1 | Dead-cat bounce (short) | B reversal | short | 5d | -40% month, +20% 3-day bounce on light volume, below 50d: bounce lacks sponsorship |
| H50.v1 | Shorted dividend payer dip | D short interest | long | 5d | Dividend payer above 200d with 5+ days-to-cover drops 7% in a week on volume: shorts overextended on a quality name |
