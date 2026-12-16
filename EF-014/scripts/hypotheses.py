"""EF-014 mosaic hypothesis registry, version 1 (v1). FROZEN 2026-12-16 before any outcome was computed.
Each hypothesis = several conditions combined; fires after the close of day t; trade enters at t+1 open,
exits at the close of day t+H. Direction +1 long / -1 short. Never edit a frozen entry: add a new id/version
in hypotheses_v2.py etc. (see REFINEMENT_PROTOCOL.md)."""
import pandas as pd, numpy as np
def base(F, min_price=3.0, min_adv=1e6):
    return F["valid_day"] & (F["craw"] >= min_price) & (F["adv20"] >= min_adv) & (F["hist"] >= 260)
def ev_up(F): return (F["gap"] >= 0.05) & (F["vz"] >= 4)
def mkt(F, s): return pd.DataFrame(np.repeat(F[s].to_numpy()[:, None], F["c"].shape[1], axis=1), index=F["c"].index, columns=F["c"].columns)
def cal(F, kind):
    d = F["c"].index; s = pd.Series(False, index=d)
    if kind == "month_end": s[:] = d.to_period("M") != d.shift(-1, freq=None).to_period("M") if False else pd.Series(d.to_period("M"), index=d).ne(pd.Series(d.to_period("M"), index=d).shift(-1)).to_numpy()
    if kind == "monday": s[:] = d.dayofweek == 0
    if kind == "dec_late": s[:] = (d.month == 12) & (d.day >= 15)
    if kind == "q_end3":
        q = pd.Series(d.to_period("Q"), index=d); last = q.ne(q.shift(-1)) | q.ne(q.shift(-2)) | q.ne(q.shift(-3)); s[:] = last.to_numpy()
    return pd.DataFrame(np.repeat(s.to_numpy()[:, None], F["c"].shape[1], axis=1), index=d, columns=F["c"].columns)
H = []
def reg(i, name, fam, dirn, hz, why):
    def deco(fn): H.append(dict(id=f"H{i:02d}.v1", name=name, family=fam, dir=dirn, horizon=hz, rationale=why, fn=fn)); return fn
    return deco
P = lambda F, k=1: F  # noqa
# ---- A. information-event drift (earnings/news proxied by gap + volume shock) ----
@reg(1, "Gap-and-go above 200d", "A event drift", 1, 20, "Large up-gap on 5x volume that closes near the high, in a long-term uptrend: under-reaction / post-event drift")
def h01(F): return base(F) & (F["gap"] >= .08) & (F["vz"] >= 5) & (F["clv"] >= .7) & (F["c"] > F["ma200"])
@reg(2, "Event gap into new 52w high", "A event drift", 1, 20, "News gap that also prints a 52-week closing high; no overhead supply, attention + anchoring")
def h02(F): return base(F, min_adv=5e6) & ev_up(F) & F["newhi252"]
@reg(3, "Gap-down recovered in uptrend", "A event drift", 1, 5, "Big gap down on volume in an uptrend that recovers intraday: sellers absorbed, overreaction")
def h03(F): return base(F) & (F["gap"] <= -.08) & (F["vz"] >= 5) & (F["c"].shift(1) > F["ma200"].shift(1)) & (F["clv"] >= .6)
@reg(4, "Failed gap-up after run (short)", "A event drift", -1, 5, "Up-gap after +30% run that closes at the low: buyers exhausted")
def h04(F): return base(F) & (F["gap"] >= .08) & (F["clv"] <= .2) & (F["vz"] >= 5) & (F["r60"] >= .3)
@reg(5, "Breakdown gap below 200d (short)", "A event drift", -1, 20, "Gap down on volume, close at low, below 200d: negative post-event drift")
def h05(F): return base(F) & (F["gap"] <= -.08) & (F["clv"] <= .2) & (F["vz"] >= 5) & (F["c"] < F["ma200"])
@reg(6, "Event follow-through day 2", "A event drift", 1, 20, "Day after an up-event, stock rises again on 2x volume: confirmation of new information")
def h06(F): return base(F) & ev_up(F).shift(1, fill_value=False) & (F["r1"] > 0) & (F["vz"] >= 2)
@reg(7, "Quiet hold after up-event", "A event drift", 1, 20, "5 days after an up-event, volatility collapses while price holds above the event-day open: accumulation")
def h07(F): return base(F) & ev_up(F).shift(5, fill_value=False) & (F["rng"].rolling(4).mean() < .5 * F["rng"].shift(5)) & (F["c"] > F["o"].shift(5)) & (F["vz"] < 1.5)
# ---- B. capitulation / reversal ----
@reg(8, "Oversold in uptrend, calm market", "B reversal", 1, 5, "Sharp 5d drop in a stock still above 200d, on volume, while the market is calm: liquidity-driven overreaction")
def h08(F): return base(F) & (F["r5"] <= -.2) & (F["rsi2"] < 5) & (F["c"] > F["ma200"]) & (F["vz"] >= 3) & (mkt(F, "spy_r5") > -.03)
@reg(9, "Washout reversal candle", "B reversal", 1, 5, "-30% month then a wide-range day closing at the high on volume: capitulation low")
def h09(F): return base(F) & (F["r20"] <= -.3) & (F["clv"] >= .8) & (F["rng"] >= 2 * F["atr20"].shift(1)) & (F["vz"] >= 3)
@reg(10, "Idiosyncratic crash on green market", "B reversal", 1, 5, "Liquid stock -15% on 5x volume while SPY is up: forced selling, overreaction")
def h10(F): return base(F, min_adv=1e7) & (F["r1"] <= -.15) & (mkt(F, "spy_r1") >= 0) & (F["vz"] >= 5)
@reg(11, "7 down days + hammer", "B reversal", 1, 5, "Seven straight down closes then a close near the high on volume: seller exhaustion")
def h11(F): return base(F) & (F["down_streak"].shift(1) >= 7) & (F["clv"] >= .7) & (F["vz"] >= 2)
@reg(12, "Panic day, fallen leader", "B reversal", 1, 5, "Market panic (SPY -2%, VIX 25+) knocks a stock that was near its high down 6%+: indiscriminate de-risking")
def h12(F): return base(F, min_adv=2e7) & (mkt(F, "spy_r1") <= -.02) & (mkt(F, "vix") >= 25) & (F["r1"] <= -.06) & (F["hi252"].shift(1) >= .9)
@reg(13, "Squeeze ignition", "D short interest", 1, 5, "High days-to-cover beaten-down stock jumps 15% in a week on volume: forced covering continues")
def h13(F): return base(F) & (F["dtc"] >= 8) & (F["r5"] >= .15) & (F["vz"] >= 3) & (F["r60"] < 0)
@reg(14, "Crowded-short capitulation", "D short interest", 1, 5, "Heavily shorted stock, -25% month, extreme RSI, closing strong: shorts take profits")
def h14(F): return base(F) & (F["dtc"] >= 7) & (F["r20"] <= -.25) & (F["rsi2"] < 10) & (F["clv"] >= .6)
# ---- C. breakout / momentum ----
@reg(15, "Compression breakout to highs", "C breakout", 1, 20, "Volatility contraction then +5% day on volume within 2% of 52w high: range expansion trend start")
def h15(F): return base(F) & (F["vol_ratio"].shift(1) <= .5) & (F["r1"] >= .05) & (F["vz"] >= 3) & (F["hi252"] >= .98)
@reg(16, "NR7 then 52w high close", "C breakout", 1, 20, "Narrowest range in 7 days followed by a 52w closing high on volume, 50d>200d")
def h16(F): return base(F) & F["nr7"].shift(1, fill_value=False) & F["newhi252"] & (F["vz"] >= 2.5) & (F["ma50"] > F["ma200"])
@reg(17, "Leader low-volume pullback", "C breakout", 1, 20, "+50% 1y leader pulls back 4-10% in a week on light volume, still above 50d: healthy dip")
def h17(F): return base(F) & (F["r252"] >= .5) & (F["r5"] >= -.10) & (F["r5"] <= -.04) & (F["vz"] <= .8) & (F["c"] > F["ma50"]) & (F["vol20"] < F["vol60"])
@reg(18, "Long-base breakout", "C breakout", 1, 20, "Six-month base (range <=35%) broken to the upside on 3x volume")
def h18(F): return base(F) & (F["hi120"] / F["lo120"] <= 1.35) & (F["c"] > F["hi120"]) & (F["vz"] >= 3)
@reg(19, "Quiet block accumulation", "H microstructure", 1, 20, "Average trade size 3x normal on 2x volume with a small price change, above 50d: institutional accumulation")
def h19(F): return base(F) & (F["tsz"] >= 3) & (F["vz"] >= 2) & (F["r1"].abs() <= .02) & (F["c"] > F["ma50"])
@reg(20, "Strength on a red day", "C breakout", 1, 20, "SPY -1% but the stock +4% closing at the high on volume near 52w high: relative strength leader")
def h20(F): return base(F) & (mkt(F, "spy_r1") <= -.01) & (F["r1"] >= .04) & (F["clv"] >= .8) & (F["vz"] >= 2.5) & (F["hi252"] >= .95)
@reg(21, "Breadth thrust leader", "C breakout", 1, 20, "Market breadth jumps from <30% to >55% above 50d within 10 days; stock prints 52w high")
def h21(F):
    b = F["breadth50"]; thrust = (b >= .55) & (b.rolling(10).min() < .30)
    return base(F) & mkt({"c": F["c"], "t": thrust.astype(float)}, "t").astype(bool) & F["newhi252"]
@reg(22, "Golden cross with thrust", "C breakout", 1, 20, "50d crosses above 200d within 3 days, 2x volume, +10% month")
def h22(F):
    x = (F["ma50"] > F["ma200"]) & (F["ma50"].shift(1) <= F["ma200"].shift(1)); x3 = x | x.shift(1, fill_value=False) | x.shift(2, fill_value=False)
    return base(F) & x3 & (F["vz"] >= 2) & (F["r20"] >= .1)
# ---- D. short interest ----
@reg(23, "Shorts pressing a new high", "D short interest", 1, 20, "Short interest up 30%+ while stock makes a 52w high on volume: shorts offside, future covering")
def h23(F): return base(F) & (F["si_chg"] >= .3) & (F["dtc"] >= 5) & F["newhi252"] & (F["vz"] >= 2)
@reg(24, "Covering exhausted (short)", "D short interest", -1, 5, "Short interest fell 30%+ after a +40% month, RSI>95: squeeze fuel spent")
def h24(F): return base(F) & (F["si_chg"] <= -.3) & (F["r20"] >= .4) & (F["rsi2"] > 95)
@reg(25, "Coiled short pile breakout", "D short interest", 1, 5, "10+ days-to-cover, compressed volatility, +5% day on 3x volume")
def h25(F): return base(F) & (F["dtc"] >= 10) & (F["vol_ratio"].shift(1) <= .7) & (F["r1"] >= .05) & (F["vz"] >= 3)
@reg(26, "Crowded short breaking down (short)", "D short interest", -1, 20, "8+ days-to-cover, below 200d, gaps down on volume: informed shorts right")
def h26(F): return base(F) & (F["dtc"] >= 8) & (F["c"] < F["ma200"]) & (F["gap"] <= -.05) & (F["vz"] >= 3)
# ---- E. corporate actions ----
@reg(27, "Dividend hike in uptrend", "E corporate action", 1, 20, "Regular dividend raised 15%+ (declaration day) while above 200d and no news gap: management confidence signal")
def h27(F): return base(F) & F["div_hike"] & (F["c"] > F["ma200"]) & (F["gap"].abs() < .05)
@reg(28, "Dividend initiation", "E corporate action", 1, 20, "First regular dividend in 2+ years of data, liquid name: signaling theory (Michaely et al.)")
def h28(F): return base(F, min_adv=2e6) & F["div_init"]
@reg(29, "Special dividend declared", "E corporate action", 1, 20, "Special cash dividend declared: excess cash return, positive signal")
def h29(F): return base(F) & F["div_special"]
@reg(30, "Dividend cut in downtrend (short)", "E corporate action", -1, 20, "Regular dividend cut 25%+ below 200d: distress drift")
def h30(F): return base(F, min_price=2) & F["div_cut"] & (F["c"] < F["ma200"])
@reg(31, "Post reverse-split decay (short)", "E corporate action", -1, 20, "Reverse split in last 5 days after -20% month: distressed issuer, dilution follows")
def h31(F): return base(F, min_price=1) & F["rsplit5"] & (F["r20"] <= -.2)
@reg(32, "Forward split momentum", "E corporate action", 1, 20, "Forward split executed in last 3 days, +50% 1y: post-split drift (Ikenberry)")
def h32(F): return base(F) & F["fsplit3"] & (F["r252"] >= .5)
# ---- F. calendar / flow ----
@reg(33, "Month-end oversold quality", "F calendar", 1, 5, "Last day of month, -8% week, above 200d, liquid: turn-of-month inflows lift dumped names")
def h33(F): return base(F, min_adv=2e7) & cal(F, "month_end") & (F["r5"] <= -.08) & (F["c"] > F["ma200"])
@reg(34, "Monday double-down reversal", "F calendar", 1, 5, "Friday -3% then Monday -6% in an uptrend: weekend-news overreaction")
def h34(F): return base(F) & cal(F, "monday") & (F["r1"] <= -.06) & (F["r1"].shift(1) <= -.03) & (F["c"].shift(2) > F["ma200"].shift(2))
@reg(35, "Tax-loss rebound", "F calendar", 1, 20, "Late December, -40% 1y loser that has stabilised (5d >=0): tax-loss selling ends (January effect)")
def h35(F): return base(F, min_adv=2e6) & cal(F, "dec_late") & (F["r252"] <= -.4) & (F["r5"] >= 0)
@reg(36, "Quarter-end dumped losers", "F calendar", 1, 5, "Last 3 days of quarter, -25% quarter, sold on volume: window-dressing pressure reverses")
def h36(F): return base(F) & cal(F, "q_end3") & (F["r60"] <= -.25) & (F["vz"] >= 2) & (F["r1"] <= -.03)
# ---- G. volatility regime ----
@reg(37, "VIX spike, high-beta laggard", "G vol regime", 1, 5, "VIX +40% in a week and >=22, top-decile volatility stock down 12%+ in 5d: risk-off overshoot")
def h37(F):
    hv = F["vol60"].rank(axis=1, pct=True) >= .9
    return base(F) & (mkt(F, "vix_r5") >= .4) & (mkt(F, "vix") >= 22) & hv & (F["r5"] <= -.12)
@reg(38, "Calm-market idiosyncratic surge", "G vol regime", 1, 20, "VIX<=15, stock +7% intraday (not a gap) on 4x volume: stock-specific information in a quiet tape")
def h38(F): return base(F) & (mkt(F, "vix") <= 15) & (F["r1"] >= .07) & (F["vz"] >= 4) & (F["gap"] <= .02)
@reg(39, "Up-streak against a down market", "G vol regime", 1, 20, "SPY down 5 days running while the stock is up 5 days running on rising volume")
def h39(F):
    s = (F["spy_r1"] < 0).astype(int); s5 = s.rolling(5).sum() == 5
    return base(F) & mkt({"c": F["c"], "t": s5.astype(float)}, "t").astype(bool) & (F["up_streak"] >= 5) & (F["vz"] >= 1.5)
# ---- H. price-volume microstructure ----
@reg(40, "Close far above VWAP", "H microstructure", 1, 5, "Closes 4%+ above VWAP at the high on volume: late-day aggressive buying, continuation")
def h40(F): return base(F) & (F["vwap_dev"] >= .04) & (F["clv"] >= .9) & (F["vz"] >= 3) & (F["r1"] >= .05)
@reg(41, "Late liquidation in uptrend", "H microstructure", 1, 5, "Closes 4%+ below VWAP at the low on volume while above 200d: forced late selling reverses")
def h41(F): return base(F) & (F["vwap_dev"] <= -.04) & (F["clv"] <= .1) & (F["vz"] >= 3) & (F["c"] > F["ma200"])
@reg(42, "Wide-range doji at 52w low", "H microstructure", 1, 20, "3x ATR range day with tiny body at a 52w low on volume: selling climax")
def h42(F): return base(F) & (F["rng"] >= 3 * F["atr20"].shift(1)) & (F["body"] <= .15) & (F["lo252"] <= 1.02) & (F["vz"] >= 3)
@reg(43, "Blow-off exhaustion (short)", "H microstructure", -1, 5, "+60% month, gaps up then closes weak on 4x volume: blow-off top")
def h43(F): return base(F) & (F["r20"] >= .6) & (F["gap"] >= .05) & (F["clv"] <= .3) & (F["vz"] >= 4)
@reg(44, "Crosses $5 on volume", "H microstructure", 1, 20, "Raw price crosses above $5 for the first time in 120 days on 3x volume: becomes eligible for institutional/margin mandates")
def h44(F):
    cr = F["craw"]; x = (cr >= 5) & (cr.shift(1).rolling(120, min_periods=100).max() < 5)
    return base(F, min_price=1) & x & (F["vz"] >= 3)
@reg(45, "Sustained attention shift", "H microstructure", 1, 20, "5d dollar volume 5x the 60d norm, +20% month, above 50d, without a single huge gap: sustained discovery")
def h45(F): return base(F) & (F["adv5"] >= 5 * F["adv60"].shift(5)) & (F["r20"] >= .2) & (F["c"] > F["ma50"]) & (F["gap"].abs().rolling(5).max() <= .08)
@reg(46, "Low-vol stealth high", "H microstructure", 1, 20, "Bottom-20% volatility stock makes a 52w closing high on 2x volume: low-vol anomaly + momentum")
def h46(F): return base(F) & (F["vol60"].rank(axis=1, pct=True) <= .2) & F["newhi252"] & (F["vz"] >= 2)
@reg(47, "Overnight gap down, intraday reclaim", "H microstructure", 1, 5, "Gaps down 3%+ but closes green on volume above 50d: overnight sellers wrong")
def h47(F): return base(F) & (F["gap"] <= -.03) & (F["r1"] > 0) & (F["vz"] >= 2.5) & (F["c"] > F["ma50"])
@reg(48, "Three-day accumulation", "H microstructure", 1, 20, "Three consecutive up days each on 2x volume closing in the top 30% of range, total gain <=12%")
def h48(F):
    d = (F["vz"] >= 2) & (F["clv"] >= .7) & (F["r1"] > 0); d3 = d & d.shift(1, fill_value=False) & d.shift(2, fill_value=False)
    return base(F) & d3 & (F["r3"] <= .12)
@reg(49, "Dead-cat bounce (short)", "B reversal", -1, 5, "-40% month, +20% 3-day bounce on light volume, below 50d: bounce lacks sponsorship")
def h49(F): return base(F) & (F["r20"] <= -.4) & (F["r3"] >= .2) & (F["vz"] <= 1.5) & (F["c"] < F["ma50"])
@reg(50, "Shorted dividend payer dip", "D short interest", 1, 5, "Dividend payer above 200d with 5+ days-to-cover drops 7% in a week on volume: shorts overextended on a quality name")
def h50(F): return base(F) & F["pays_div"] & (F["dtc"] >= 5) & (F["c"] > F["ma200"]) & (F["r5"] <= -.07) & (F["vz"] >= 2)
