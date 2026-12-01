"""Chaski Backtest Reality Check v0 — checks fixed by PREREG.md (do not change thresholds without a new pre-registration)."""
from __future__ import annotations
import math
from dataclasses import dataclass, field
import numpy as np
from scipy.stats import norm, skew, kurtosis, ttest_ind

VERSION = "v1"  # v0 = commit 5d612fb

EULER = 0.5772156649015329


def sharpe(x: np.ndarray) -> float:
    x = np.asarray(x, float)
    sd = x.std(ddof=1)
    return float(x.mean() / sd) if sd > 0 else 0.0


def deflated_sharpe(x: np.ndarray, n_trials: int) -> tuple[float, float]:
    """Bailey & López de Prado (2014). Returns (DSR probability, z). Per-period SR; null SR variance 1/(T-1)."""
    x = np.asarray(x, float)
    T = len(x)
    sr = sharpe(x)
    g3 = float(skew(x))
    g4 = float(kurtosis(x, fisher=False))
    n = max(int(n_trials), 1)
    if n == 1:
        sr0 = 0.0
    else:
        v = 1.0 / (T - 1)
        sr0 = math.sqrt(v) * ((1 - EULER) * norm.ppf(1 - 1 / n) + EULER * norm.ppf(1 - 1 / (n * math.e)))
    denom = math.sqrt(max(1 - g3 * sr + (g4 - 1) / 4 * sr * sr, 1e-12))
    z = (sr - sr0) * math.sqrt(T - 1) / denom
    return float(norm.cdf(z)), float(z)


@dataclass
class Report:
    flags: list[str] = field(default_factory=list)
    metrics: dict = field(default_factory=dict)

    @property
    def verdict(self) -> str:
        return "PASS" if not self.flags else "FAIL"


def _returns_checks(r: np.ndarray, n_trials: int, ppy: int, rep: Report) -> None:
    dsr, z = deflated_sharpe(r, n_trials)
    rep.metrics.update(sharpe_annual=sharpe(r) * math.sqrt(ppy), dsr=dsr, dsr_z=z, n_trials=n_trials, T=len(r))
    if dsr < 0.95:
        rep.flags.append("C3_overfit_or_no_edge")
    k = len(r) // 3
    if r.mean() > 0 and k > 1:
        e, l = r[: len(r) - k], r[len(r) - k:]
        p = float(ttest_ind(l, e, equal_var=False, alternative="less").pvalue)
        rep.metrics.update(early_mean=float(e.mean()), late_mean=float(l.mean()), decay_p=p)
        if l.mean() < 0.5 * e.mean() and p < 0.05:  # v1: significance gate
            rep.flags.append("C4_in_sample_decay")


def check_returns(r, n_trials: int = 1, ppy: int = 252) -> Report:
    rep = Report()
    _returns_checks(np.asarray(r, float), n_trials, ppy, rep)
    return rep


def check_positions(prices, pos, claimed, n_trials: int = 1, cost_bps: float = 10.0, ppy: int = 252) -> Report:
    """prices[t], pos[t] decided at close t, claimed[t] = return the user attributes to bar t's position."""
    p = np.asarray(prices, float)
    pos = np.asarray(pos, float)
    claimed = np.asarray(claimed, float)
    ret = np.zeros_like(p)
    ret[1:] = p[1:] / p[:-1] - 1
    same = pos * ret                       # uses bar t's own return: look-ahead
    nxt = np.zeros_like(p)
    nxt[:-1] = pos[:-1] * ret[1:]          # realisable: position earns next bar
    rep = Report()
    c_same = float(np.corrcoef(claimed[1:-1], same[1:-1])[0, 1])
    c_next = float(np.corrcoef(claimed[1:-1], nxt[1:-1])[0, 1])
    rep.metrics.update(corr_same_bar=c_same, corr_next_bar=c_next)
    if c_same > c_next and c_same > 0.5:
        rep.flags.append("C1_lookahead")
    turn = np.abs(np.diff(pos, prepend=0.0))
    gross = nxt[:-1]
    net = gross - turn[:-1] * cost_bps / 1e4
    sg, sn = sharpe(gross), sharpe(net)
    rep.metrics.update(gross_sharpe_annual=sg * math.sqrt(ppy), net_sharpe_annual=sn * math.sqrt(ppy),
                       breakeven_cost_bps=float(gross.mean() / max(turn[:-1].mean(), 1e-12) * 1e4))
    t_gross = sg * math.sqrt(len(gross))
    rep.metrics["gross_t"] = t_gross
    if t_gross >= 2 and (net.mean() <= 0 or sn < 0.5 * sg):  # v1: only when gross edge is significant
        rep.flags.append("C2_costs")
    _returns_checks(net, n_trials, ppy, rep)  # C3/C4 on the realisable, net series
    return rep


def check_fills(fills, ask_at, latency_ms: float = 250.0) -> Report:
    """C5 fill realism. fills: iterable of dicts {t_ms, token, price, payoff} (payoff = settlement value per share).
    ask_at(token, t_ms) -> best ask at or before t_ms (None if unknown). Reachable if ask at t+L <= claimed price."""
    rep = Report()
    n = reach = 0
    pnl_naive = pnl_real = 0.0
    for f in fills:
        n += 1
        pnl_naive += f["payoff"] - f["price"]
        a = ask_at(f["token"], f["t_ms"] + latency_ms)
        if a is not None and a <= f["price"]:
            reach += 1
            pnl_real += f["payoff"] - f["price"]
    share = reach / n if n else float("nan")
    rep.metrics.update(n_fills=n, reachable=reach, reachable_share=share, latency_ms=latency_ms,
                       pnl_naive_per_share_total=pnl_naive, pnl_realistic_total=pnl_real)
    if n and share < 0.5:
        rep.flags.append("C5_unreachable_fills")
    return rep
