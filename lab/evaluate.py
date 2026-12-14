"""Backtest evaluation with built-in bias controls.

Conventions (enforced here, not by each experiment):
* `weights` are decided with information up to the close of day t and earn
  the return of day t+1. evaluate() does the shift; never pre-shift.
* Costs: `cost_bps` per unit of one-way turnover (|w_t - w_{t-1}| summed).
* HOLDOUT: data on/after HOLDOUT_START is cut off unless holdout=True, and a
  holdout run is only allowed for a strategy id listed in SURVIVORS.md and is
  appended to HOLDOUT_LOG.md. One look per frozen strategy version.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
HOLDOUT_START = pd.Timestamp("2023-01-01")
TRADING_DAYS = 252


def discovery(df):
    """Slice any Series/DataFrame to the discovery period (before holdout)."""
    return df.loc[df.index < HOLDOUT_START]


def _holdout_guard(strategy_id: str) -> None:
    surv = (ROOT / "SURVIVORS.md").read_text()
    if f"[{strategy_id}]" not in surv:
        raise PermissionError(f"{strategy_id} is not a frozen survivor in SURVIVORS.md; holdout is locked.")
    log = ROOT / "HOLDOUT_LOG.md"
    prev = log.read_text() if log.exists() else ""
    if f"| {strategy_id} |" in prev:
        raise PermissionError(f"{strategy_id} already had its holdout look. Register a new version instead.")
    with log.open("a") as f:
        f.write(f"| {datetime.now(timezone.utc).isoformat(timespec='seconds')} | {strategy_id} |\n")


def max_drawdown(eq: pd.Series) -> float:
    return float((eq / eq.cummax() - 1).min())


def newey_west_t(x: pd.Series, lags: int | None = None) -> float:
    x = pd.Series(x).dropna().values
    n = len(x)
    if n < 20:
        return float("nan")
    lags = lags if lags is not None else int(4 * (n / 100) ** (2 / 9))
    mu = x.mean()
    e = x - mu
    s = e @ e / n
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        s += 2 * w * (e[L:] @ e[:-L]) / n
    return float(mu / np.sqrt(s / n)) if s > 0 else float("nan")


def deflated_sharpe(sr_ann: float, n_obs: int, n_trials: int, skew: float, kurt: float,
                    sr_trials_std_ann: float = 0.5) -> float:
    """Bailey & Lopez de Prado deflated Sharpe ratio (probability true SR > 0
    after selecting the best of n_trials). Inputs annualised; converted to daily."""
    if n_trials < 1 or n_obs < 30:
        return float("nan")
    sr = sr_ann / np.sqrt(TRADING_DAYS)
    sd = sr_trials_std_ann / np.sqrt(TRADING_DAYS)
    g = 0.5772156649
    e_max = sd * ((1 - g) * stats.norm.ppf(1 - 1 / max(n_trials, 2)) + g * stats.norm.ppf(1 - 1 / (max(n_trials, 2) * np.e)))
    denom = np.sqrt(max(1e-12, 1 - skew * sr + (kurt - 1) / 4 * sr ** 2))
    return float(stats.norm.cdf((sr - e_max) * np.sqrt(n_obs - 1) / denom))


def block_bootstrap_sharpe_ci(r: pd.Series, block: int = 20, n: int = 2000, seed: int = 7):
    x = pd.Series(r).dropna().values
    if len(x) < 4 * block:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(len(x) / block))
    out = np.empty(n)
    for i in range(n):
        starts = rng.integers(0, len(x) - block, nb)
        s = np.concatenate([x[j:j + block] for j in starts])[: len(x)]
        out[i] = s.mean() / s.std(ddof=1) * np.sqrt(TRADING_DAYS) if s.std() > 0 else 0
    return (float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)))


def summarize(r: pd.Series, turnover: pd.Series | None = None, exposure: pd.Series | None = None) -> dict:
    r = pd.Series(r).dropna()
    if len(r) < 2:
        return {"n_days": len(r)}
    eq = (1 + r).cumprod()
    yrs = len(r) / TRADING_DAYS
    sd = r.std(ddof=1)
    out = {
        "start": str(r.index[0].date()), "end": str(r.index[-1].date()), "n_days": int(len(r)),
        "cagr": float(eq.iloc[-1] ** (1 / yrs) - 1) if eq.iloc[-1] > 0 else -1.0,
        "ann_vol": float(sd * np.sqrt(TRADING_DAYS)),
        "sharpe": float(r.mean() / sd * np.sqrt(TRADING_DAYS)) if sd > 0 else float("nan"),
        "t_stat": float(r.mean() / sd * np.sqrt(len(r))) if sd > 0 else float("nan"),
        "nw_t": newey_west_t(r),
        "max_dd": max_drawdown(eq),
        "skew": float(stats.skew(r)), "kurt": float(stats.kurtosis(r, fisher=False)),
        "hit_rate_active": float((r[r != 0] > 0).mean()) if (r != 0).any() else float("nan"),
    }
    if turnover is not None:
        out["ann_turnover"] = float(turnover.reindex(r.index).fillna(0).sum() / yrs)
    if exposure is not None:
        out["avg_gross_exposure"] = float(exposure.reindex(r.index).abs().mean())
    out["sharpe_ci95"] = block_bootstrap_sharpe_ci(r)
    return out


def evaluate(weights: pd.DataFrame | pd.Series, returns: pd.DataFrame | pd.Series, cost_bps: float = 2.0,
             holdout: bool = False, strategy_id: str | None = None, subperiods: list[tuple[str, str]] | None = None,
             n_trials: int | None = None) -> dict:
    """Return dict with net/gross daily returns and summary stats."""
    if isinstance(weights, pd.Series):
        weights = weights.to_frame("asset")
        returns = returns.to_frame("asset") if isinstance(returns, pd.Series) else returns
    weights, returns = weights.align(returns, join="inner", axis=0)
    weights = weights[returns.columns.intersection(weights.columns)].fillna(0.0)
    returns = returns[weights.columns]
    if holdout:
        if not strategy_id:
            raise ValueError("holdout=True requires strategy_id")
        _holdout_guard(strategy_id)
    else:
        weights, returns = discovery(weights), discovery(returns)
    w_held = weights.shift(1).fillna(0.0)  # decided at t, held over t+1
    gross = (w_held * returns.fillna(0.0)).sum(axis=1)
    turnover = weights.diff().abs().sum(axis=1).fillna(weights.abs().sum(axis=1))
    cost = turnover.shift(1).fillna(0.0) * cost_bps / 1e4
    net = gross - cost
    first = w_held.abs().sum(axis=1).ne(0).idxmax()
    gross, net = gross.loc[first:], net.loc[first:]
    res = {"net": net, "gross": gross, "turnover": turnover.loc[first:],
           "stats_net": summarize(net, turnover, w_held.abs().sum(axis=1)), "stats_gross": summarize(gross)}
    if n_trials:
        s = res["stats_net"]
        res["stats_net"]["deflated_sharpe_prob"] = deflated_sharpe(s["sharpe"], s["n_days"], n_trials, s["skew"], s["kurt"])
    if subperiods:
        res["subperiods"] = {f"{a}..{b}": summarize(net.loc[a:b]) for a, b in subperiods}
    return res


def breakeven_cost_bps(gross: pd.Series, turnover: pd.Series) -> float:
    """Cost per unit turnover that drives mean net return to zero."""
    t = turnover.shift(1).reindex(gross.index).fillna(0).sum()
    return float(gross.sum() / t * 1e4) if t > 0 else float("inf")


def n_trials_so_far() -> int:
    p = ROOT / "EXPERIMENTS.csv"
    if not p.exists():
        return 1
    try:
        df = pd.read_csv(p)
        return max(1, int(df.get("n_variants", pd.Series([1] * len(df))).fillna(1).sum()))
    except Exception:
        return max(1, sum(1 for _ in p.open()) - 1)


def fmt(stats_: dict) -> str:
    keys = ["start", "end", "n_days", "cagr", "ann_vol", "sharpe", "nw_t", "max_dd", "ann_turnover", "sharpe_ci95",
            "deflated_sharpe_prob"]
    parts = []
    for k in keys:
        if k in stats_:
            v = stats_[k]
            if isinstance(v, float):
                v = f"{v:.3f}"
            elif isinstance(v, tuple):
                v = f"({v[0]:.2f}, {v[1]:.2f})"
            parts.append(f"{k}={v}")
    return " ".join(parts)
