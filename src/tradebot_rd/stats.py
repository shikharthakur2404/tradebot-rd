"""Institutional anti-overfitting statistical lab (pure NumPy + SciPy)."""

from __future__ import annotations

import math

import numpy as np
from scipy.stats import kurtosis, norm, skew

from tradebot_rd import GateCheck, StrategyMetrics, TradeRecord


def compute_drawdown_curve(equity: np.ndarray) -> np.ndarray:
    """Return fractional drawdown curve (<= 0.0)."""
    running_max = np.maximum.accumulate(equity)
    return (equity / np.maximum(running_max, 1e-12)) - 1.0


def deflated_sharpe_ratio(
    returns: np.ndarray,
    n_trials: int = 1,
    periods_per_year: int = 252,
) -> float:
    """Probability [0, 1] that observed Sharpe beats luck after multiple-testing penalty.

    Implements Bailey & Lopez de Prado (2014) Deflated Sharpe Ratio.
    """
    n = len(returns)
    if n < 30:
        return 0.0
    std = float(np.std(returns, ddof=1))
    if std <= 1e-12:
        return 0.0
    sr_daily = float(np.mean(returns)) / std
    sk = float(skew(returns)) if n > 5 else 0.0
    ku = float(kurtosis(returns, fisher=False)) if n > 5 else 3.0  # normal kurtosis = 3

    # Expected maximum Sharpe across n_trials independent noise tests.
    if n_trials <= 1:
        sr_bench = 0.0
    else:
        emc = 0.5772156649
        z1 = float(norm.ppf(1.0 - 1.0 / n_trials))
        z2 = float(norm.ppf(1.0 - 1.0 / (n_trials * math.e)))
        sr_std_trials = 1.0 / math.sqrt(max(1.0, n - 1.0))
        sr_bench = sr_std_trials * ((1.0 - emc) * z1 + emc * z2)

    denom_sq = max(1e-8, 1.0 - sk * sr_daily + ((ku - 1.0) / 4.0) * (sr_daily * sr_daily))
    z_stat = (sr_daily - sr_bench) * math.sqrt(n - 1.0) / math.sqrt(denom_sq)
    return round(float(norm.cdf(z_stat)), 4)


def monte_carlo_bootstrap(
    returns: np.ndarray,
    n_sims: int = 5000,
    seed: int = 42,
    periods_per_year: int = 252,
) -> tuple[float, float, float]:
    """Bootstrap trade/daily returns -> (p05 CAGR%, p50 CAGR%, p95 MaxDD%)."""
    n = len(returns)
    if n < 30:
        return 0.0, 0.0, 0.0
    rng = np.random.default_rng(seed)
    # Block-size 5 preserves short-term volatility clustering better than i.i.d. draws.
    block = 5
    n_blocks = max(1, (n + block - 1) // block)
    years = n / float(periods_per_year)

    cagrs = np.empty(n_sims, dtype=float)
    max_dds = np.empty(n_sims, dtype=float)

    for s in range(n_sims):
        starts = rng.integers(0, max(1, n - block + 1), size=n_blocks)
        idx = np.concatenate([np.arange(st, st + block) for st in starts])[:n]
        path = returns[idx]
        eq = np.cumprod(1.0 + path)
        total = max(float(eq[-1]), 1e-6)
        cagrs[s] = ((total ** (1.0 / years)) - 1.0) * 100.0 if years > 0 else 0.0
        peaks = np.maximum.accumulate(eq)
        max_dds[s] = float(np.min((eq / np.maximum(peaks, 1e-12)) - 1.0)) * 100.0

    p05_cagr = round(float(np.percentile(cagrs, 5)), 2)
    p50_cagr = round(float(np.percentile(cagrs, 50)), 2)
    p95_worst_dd = round(float(np.percentile(max_dds, 5)), 2)  # most negative 5% tail
    return p05_cagr, p50_cagr, p95_worst_dd


def fractional_kelly_pct(trades: list[TradeRecord], fraction: float = 0.25) -> float:
    """Compute capped fractional Kelly sizing % from closed trade distribution."""
    if len(trades) < 5:
        return 0.0
    wins = [t.net_return_pct for t in trades if t.net_return_pct > 0]
    losses = [abs(t.net_return_pct) for t in trades if t.net_return_pct <= 0]
    if not wins or not losses:
        return 0.0
    w = len(wins) / len(trades)
    avg_win = sum(wins) / len(wins)
    avg_loss = sum(losses) / len(losses)
    if avg_loss <= 1e-9:
        return 0.0
    payoff = avg_win / avg_loss
    full_k = w - ((1.0 - w) / payoff)
    return round(max(0.0, min(100.0, full_k * fraction * 100.0)), 2)


def compute_metrics(
    daily_returns: np.ndarray,
    weights: np.ndarray,
    trades: list[TradeRecord],
    n_trials: int = 1,
    periods_per_year: int = 252,
    run_mc: bool = True,
) -> StrategyMetrics:
    """Compute full institutional risk-adjusted telemetry for a return series."""
    n = len(daily_returns)
    if n == 0:
        return StrategyMetrics(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)

    equity = np.cumprod(1.0 + daily_returns)
    total_ret = (float(equity[-1]) - 1.0) * 100.0
    years = n / float(periods_per_year)
    cagr = ((max(float(equity[-1]), 1e-6) ** (1.0 / years)) - 1.0) * 100.0 if years > 0 else 0.0

    std = float(np.std(daily_returns, ddof=1)) if n > 1 else 0.0
    ann_vol = std * math.sqrt(periods_per_year) * 100.0
    sharpe = (float(np.mean(daily_returns)) / std) * math.sqrt(periods_per_year) if std > 1e-12 else 0.0

    downside = daily_returns[daily_returns < 0]
    down_std = float(np.std(downside, ddof=1)) if len(downside) > 1 else 0.0
    sortino = (float(np.mean(daily_returns)) / down_std) * math.sqrt(periods_per_year) if down_std > 1e-12 else 0.0

    dd_curve = compute_drawdown_curve(equity)
    max_dd = float(np.min(dd_curve)) * 100.0
    calmar = cagr / abs(max_dd) if abs(max_dd) > 1e-6 else 0.0

    exposure = float(np.mean(np.abs(weights) > 1e-6)) * 100.0
    deltas = np.abs(np.diff(np.concatenate(([0.0], weights))))
    turnover_ann = float(np.sum(deltas) / years) if years > 0 else 0.0

    wins = [t.net_return_pct for t in trades if t.net_return_pct > 0]
    losses = [abs(t.net_return_pct) for t in trades if t.net_return_pct <= 0]
    win_rate = (len(wins) / len(trades) * 100.0) if trades else 0.0
    profit_factor = (sum(wins) / sum(losses)) if losses and sum(losses) > 0 else (9.99 if wins else 0.0)

    dsr = deflated_sharpe_ratio(daily_returns, n_trials=n_trials, periods_per_year=periods_per_year)
    p05, p50, p95_dd = (
        monte_carlo_bootstrap(daily_returns, n_sims=2000, periods_per_year=periods_per_year)
        if run_mc
        else (0.0, 0.0, 0.0)
    )
    k_q = fractional_kelly_pct(trades, fraction=0.25)

    return StrategyMetrics(
        total_return_pct=round(total_ret, 2),
        cagr_pct=round(cagr, 2),
        ann_volatility_pct=round(ann_vol, 2),
        sharpe=round(sharpe, 3),
        sortino=round(sortino, 3),
        calmar=round(calmar, 3),
        max_drawdown_pct=round(max_dd, 2),
        exposure_pct=round(exposure, 1),
        turnover_ann=round(turnover_ann, 2),
        trade_count=len(trades),
        win_rate_pct=round(win_rate, 1),
        profit_factor=round(profit_factor, 2),
        dsr_prob=dsr,
        mc_p05_cagr_pct=p05,
        mc_p50_cagr_pct=p50,
        mc_p95_max_dd_pct=p95_dd,
        kelly_quarter_pct=k_q,
    )


def evaluate_promotion_gates(
    full_m: StrategyMetrics,
    oos_m: StrategyMetrics,
    bench_sharpe: float,
    bench_max_dd: float,
    live_paper_days: int = 0,
) -> tuple[list[GateCheck], str]:
    """Strict 5-gate paper -> micro-live audit (never approves live without 90+ forward days)."""
    gates = [
        GateCheck(
            name="OOS Positive Net Return",
            passed=oos_m.total_return_pct > 0.0,
            detail=f"OOS net return {oos_m.total_return_pct:+.2f}% (after fees & slippage)",
        ),
        GateCheck(
            name="Deflated Sharpe Ratio > 0.95",
            passed=full_m.dsr_prob > 0.95,
            detail=f"DSR={full_m.dsr_prob:.3f} (threshold > 0.95)",
        ),
        GateCheck(
            name="Monte Carlo 95th-pct DD < 25%",
            passed=abs(full_m.mc_p95_max_dd_pct) < 25.0,
            detail=f"MC p95 worst DD {full_m.mc_p95_max_dd_pct:.2f}%",
        ),
        GateCheck(
            name="Beats Benchmark Risk-Adjusted",
            passed=oos_m.sharpe >= bench_sharpe or abs(oos_m.max_drawdown_pct) < abs(bench_max_dd) * 0.65,
            detail=f"OOS Sharpe {oos_m.sharpe:.2f} vs B&H {bench_sharpe:.2f} | DD {oos_m.max_drawdown_pct:.1f}% vs {bench_max_dd:.1f}%",
        ),
        GateCheck(
            name="90+ Forward Paper Days (No Reset)",
            passed=live_paper_days >= 90,
            detail=f"{live_paper_days}/90 forward paper days logged",
        ),
    ]
    if all(g.passed for g in gates):
        return gates, "ELIGIBLE_FOR_PERSONAL_MICRO_LIVE_REVIEW"
    if gates[0].passed and gates[2].passed and gates[3].passed:
        return gates, "PAPER_FORWARD_TEST_CANDIDATE"
    return gates, "REJECT_STAY_IN_RESEARCH"
