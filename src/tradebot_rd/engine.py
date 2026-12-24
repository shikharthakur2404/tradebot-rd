"""Friction-aware, ZERO look-ahead backtesting engine with trade extraction."""

from __future__ import annotations

from bisect import bisect_right
from typing import Any, Optional

import numpy as np

from tradebot_rd import BacktestReport, OHLCVBar, StrategyMetrics, TradeRecord
from tradebot_rd.data import DEFAULT_UNIVERSE, eu_tag
from tradebot_rd.stats import compute_drawdown_curve, compute_metrics, evaluate_promotion_gates
from tradebot_rd.strategies import (
    strategy_buy_and_hold,
    strategy_donchian_breakout_atr,
    strategy_regime_sma_vol,
    strategy_sma_crossover,
)

STRATEGIES = ("buy_and_hold", "regime_sma_vol", "donchian_breakout_atr", "sma_crossover")
# Every symbol x strategy pair counts as a try at getting lucky, however few one command runs.
N_TRIALS = len(DEFAULT_UNIVERSE) * (len(STRATEGIES) - 1)
STANDARD_FRICTION = (10.0 + 5.0) / 10_000.0  # default slippage + fee per side
# The 200-day average needs 200 closes. Results start there, so holding gets no head start while rules wait.
FIRST_BAR = 199
# Nearby values of the setting each rule depends on most.
SETTINGS = {
    "regime_sma_vol": ("sma_window", (100, 150, 200, 250, 300)),
    "donchian_breakout_atr": ("entry_window", (35, 45, 55, 65, 75)),
    "sma_crossover": ("slow_window", (100, 150, 200, 250, 300)),
}


def _periods_per_year(symbol: str) -> int:
    return 365 if symbol.upper().endswith("-USD") else 252


def _net_returns(
    closes: np.ndarray, target_weights: np.ndarray, friction_unit: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Daily (asset returns, executed weights, strategy returns after friction)."""
    asset_rets = np.zeros(len(closes), dtype=float)
    asset_rets[1:] = (closes[1:] / closes[:-1]) - 1.0

    # CRITICAL ANTI-LOOKAHEAD: signal computed at close t-1 executes for return on day t.
    exec_weights = np.zeros(len(closes), dtype=float)
    exec_weights[1:] = target_weights[:-1]

    turnover = np.abs(np.diff(np.concatenate(([0.0], exec_weights))))
    return asset_rets, exec_weights, (exec_weights * asset_rets) - (turnover * friction_unit)


def calendar_returns(dates: list[str], returns: np.ndarray) -> dict[str, float]:
    """Compounded return in % for every month ("2026-03") and year ("2026"). Adding 0.0 turns -0.0 into 0.0."""
    growth: dict[str, float] = {}
    for date, ret in zip(dates, returns):
        for period in (date[:7], date[:4]):
            growth[period] = growth.get(period, 1.0) * (1.0 + float(ret))
    return {period: round((g - 1.0) * 100.0, 1) + 0.0 for period, g in growth.items()}


def start_date_test(rule: np.ndarray, hold: np.ndarray, periods_per_year: int = 252) -> list[dict[str, Any]]:
    """How every possible 1, 3 and 5 year stretch ended, so the verdict does not hang on one start date."""
    rows = []
    for years in (1, 3, 5):
        n = years * periods_per_year
        if len(rule) <= n:
            break
        rule_rets, hold_rets = rule[n:] / rule[:-n] - 1.0, hold[n:] / hold[:-n] - 1.0
        rows.append(
            {
                "years": years,
                "rule_ahead_pct": round(float(np.mean(rule_rets > hold_rets)) * 100.0, 1),
                "rule_worst_pct": round(float(rule_rets.min()) * 100.0, 1),
                "hold_worst_pct": round(float(hold_rets.min()) * 100.0, 1),
            }
        )
    return rows


def compare_settings(symbol: str, strategy_name: str, bars: list[OHLCVBar], friction_unit: float) -> dict[str, Any]:
    """Results with nearby settings over the same days; a sound rule should not need one exact number."""
    param, values = SETTINGS[strategy_name]
    start = max(FIRST_BAR, max(values) - 1)
    closes = np.array([b.close for b in bars[start:]], dtype=float)
    periods = _periods_per_year(symbol)
    if len(closes) < periods:
        return {"rows": [], "hold_cagr_pct": 0.0}
    rows = []
    for value in values:
        weights, _ = strategy_signal(symbol, strategy_name, bars, **{param: value})
        asset_rets, exec_weights, net_rets = _net_returns(closes, weights[start:], friction_unit)
        m = compute_metrics(net_rets, exec_weights, [], periods_per_year=periods, run_mc=False)
        rows.append({"days": value, "cagr_pct": m.cagr_pct, "max_drawdown_pct": m.max_drawdown_pct})
    hold = compute_metrics(asset_rets, np.ones(len(closes)), [], periods_per_year=periods, run_mc=False)
    return {"rows": rows, "hold_cagr_pct": hold.cagr_pct}


def summarize_symbol(symbol: str, bars: list[OHLCVBar]) -> dict[str, Any]:
    """Current position and long-run result of every strategy at standard costs, without the slow Monte Carlo."""
    closes = np.array([b.close for b in bars[FIRST_BAR:]], dtype=float)
    periods = _periods_per_year(symbol)
    strategies = {}
    for name in STRATEGIES[1:]:
        weights, _ = strategy_signal(symbol, name, bars)
        asset_rets, exec_weights, net_rets = _net_returns(closes, weights[FIRST_BAR:], STANDARD_FRICTION)
        m = compute_metrics(net_rets, exec_weights, [], periods_per_year=periods, run_mc=False)
        strategies[name] = {"weight": round(float(weights[-1]), 2), "cagr_pct": m.cagr_pct}
    hold = compute_metrics(asset_rets, np.ones(len(closes)), [], periods_per_year=periods, run_mc=False)
    return {"symbol": symbol, "date": bars[-1].date, "strategies": strategies, "hold_cagr_pct": hold.cagr_pct}


def forward_metrics(
    bars: list[OHLCVBar], signals: list[dict[str, Any]], friction_unit: float, periods_per_year: int = 252
) -> tuple[StrategyMetrics, StrategyMetrics]:
    """(paper result, buy & hold) since the first logged signal; a logged weight holds until the next log."""
    logged = {s["signal_date"]: float(s["target_weight"]) for s in signals}
    days = sorted(logged)
    # Prices come from today's adjusted history, so later dividends and splits cannot distort the result.
    bars = [b for b in bars if days and b.date >= days[0]]
    closes = np.array([b.close for b in bars], dtype=float)
    weights = np.array([logged[days[bisect_right(days, b.date) - 1]] for b in bars], dtype=float)
    asset_rets, exec_weights, net_rets = _net_returns(closes, weights, friction_unit)
    return (
        compute_metrics(net_rets, exec_weights, [], periods_per_year=periods_per_year, run_mc=False),
        compute_metrics(asset_rets, np.ones(len(closes)), [], periods_per_year=periods_per_year, run_mc=False),
    )


def _extract_trades(
    symbol: str,
    strategy: str,
    dates: list[str],
    closes: np.ndarray,
    executed_weights: np.ndarray,
    friction_rate_per_unit: float,
) -> list[TradeRecord]:
    """Extract round-trip trades from lagged executed position weights."""
    trades: list[TradeRecord] = []
    in_pos = False
    entry_idx = 0
    entry_weight = 0.0

    for i in range(len(executed_weights)):
        w = float(executed_weights[i])
        if not in_pos and w > 1e-6:
            in_pos = True
            entry_idx = i
            entry_weight = w
        elif in_pos and w <= 1e-6:
            exit_idx = i
            ep = float(closes[max(0, entry_idx - 1)])
            xp = float(closes[max(0, exit_idx - 1)])
            gross = ((xp / ep) - 1.0) * 100.0 if ep > 0 else 0.0
            fric = (2.0 * friction_rate_per_unit) * 100.0
            trades.append(
                TradeRecord(
                    symbol=symbol,
                    strategy=strategy,
                    entry_date=dates[entry_idx],
                    exit_date=dates[exit_idx],
                    entry_price=round(ep, 4),
                    exit_price=round(xp, 4),
                    weight=round(entry_weight, 2),
                    gross_return_pct=round(gross, 2),
                    net_return_pct=round(gross - fric, 2),
                    friction_pct=round(fric, 3),
                    holding_days=max(1, exit_idx - entry_idx),
                )
            )
            in_pos = False
            entry_weight = 0.0

    return trades


def simulate_weights(
    symbol: str,
    strategy_name: str,
    bars: list[OHLCVBar],
    target_weights: np.ndarray,
    regimes: list[str],
    slippage_bps_side: float = 10.0,
    fee_bps_side: float = 5.0,
    n_trials: int = 1,
    oos_fraction: float = 0.35,
    periods_per_year: int = 252,
    forward_signals: Optional[list[dict[str, Any]]] = None,
) -> BacktestReport:
    """Apply strict 1-bar execution lag + slippage/fees + one in-sample/out-of-sample split."""
    if len(bars) < 30:
        raise ValueError(f"Need at least 30 daily bars for {symbol}, got {len(bars)}.")

    dates = [b.date for b in bars]
    closes = np.array([b.close for b in bars], dtype=float)
    friction_unit = (slippage_bps_side + fee_bps_side) / 10_000.0
    bench_rets, exec_weights, net_rets = _net_returns(closes, target_weights, friction_unit)
    bench_weights = np.ones(len(closes), dtype=float)

    trades = _extract_trades(symbol, strategy_name, dates, closes, exec_weights, friction_unit)
    split_idx = int(len(bars) * (1.0 - oos_fraction))
    split_idx = max(20, min(len(bars) - 20, split_idx))

    is_trades = [t for t in trades if t.exit_date < dates[split_idx]]
    oos_trades = [t for t in trades if t.exit_date >= dates[split_idx]]

    full_m = compute_metrics(net_rets, exec_weights, trades, n_trials=n_trials, periods_per_year=periods_per_year, run_mc=True)
    is_m = compute_metrics(net_rets[:split_idx], exec_weights[:split_idx], is_trades, n_trials=n_trials, periods_per_year=periods_per_year, run_mc=False)
    oos_m = compute_metrics(net_rets[split_idx:], exec_weights[split_idx:], oos_trades, n_trials=n_trials, periods_per_year=periods_per_year, run_mc=False)

    bench_full = compute_metrics(bench_rets, bench_weights, [], n_trials=1, periods_per_year=periods_per_year, run_mc=False)
    bench_oos = compute_metrics(bench_rets[split_idx:], bench_weights[split_idx:], [], n_trials=1, periods_per_year=periods_per_year, run_mc=False)

    forward_signals = forward_signals or []
    forward_m, forward_bench = forward_metrics(bars, forward_signals, friction_unit, periods_per_year)

    gates, verdict = evaluate_promotion_gates(
        full_m=full_m,
        oos_m=oos_m,
        bench_sharpe=bench_oos.sharpe,
        bench_max_dd=bench_oos.max_drawdown_pct,
        forward_days=len(forward_signals),
        forward_m=forward_m,
        forward_bench=forward_bench,
    )

    eq_curve = np.cumprod(1.0 + net_rets)
    b_curve = np.cumprod(1.0 + bench_rets)
    dd_curve = compute_drawdown_curve(eq_curve) * 100.0

    return BacktestReport(
        symbol=symbol.upper(),
        eu_tag=eu_tag(symbol),
        strategy=strategy_name,
        start_date=dates[0],
        end_date=dates[-1],
        bars=len(bars),
        current_regime=regimes[-1] if regimes else "UNKNOWN",
        current_target_weight=round(float(target_weights[-1]), 2),
        slippage_bps_side=slippage_bps_side,
        fee_bps_side=fee_bps_side,
        full_metrics=full_m,
        is_metrics=is_m,
        oos_metrics=oos_m,
        benchmark_cagr_pct=bench_full.cagr_pct,
        benchmark_max_dd_pct=bench_full.max_drawdown_pct,
        benchmark_sharpe=bench_full.sharpe,
        forward_days=len(forward_signals),
        forward_return_pct=forward_m.total_return_pct,
        forward_benchmark_return_pct=forward_bench.total_return_pct,
        promotion_gates=gates,
        verdict=verdict,
        dates=dates,
        equity_curve=eq_curve.round(4).tolist(),
        benchmark_curve=b_curve.round(4).tolist(),
        drawdown_curve=dd_curve.round(2).tolist(),
        weight_curve=exec_weights.round(2).tolist(),
        calendar_returns=calendar_returns(dates, net_rets),
        benchmark_calendar_returns=calendar_returns(dates, bench_rets),
        trades=trades[-40:],
    )


def strategy_signal(
    symbol: str, strategy_name: str, bars: list[OHLCVBar], **settings: int
) -> tuple[np.ndarray, list[str]]:
    """Target weight and regime label per bar for a named strategy; settings override its defaults."""
    highs = np.array([b.high for b in bars], dtype=float)
    lows = np.array([b.low for b in bars], dtype=float)
    closes = np.array([b.close for b in bars], dtype=float)
    if strategy_name == "buy_and_hold":
        return strategy_buy_and_hold(closes), ["ALWAYS_LONG"] * len(closes)
    if strategy_name == "regime_sma_vol":
        return strategy_regime_sma_vol(closes, periods_per_year=_periods_per_year(symbol), **settings)
    if strategy_name == "donchian_breakout_atr":
        return strategy_donchian_breakout_atr(highs, lows, closes, **settings)
    if strategy_name == "sma_crossover":
        return strategy_sma_crossover(closes, **settings)
    raise ValueError(f"Unknown strategy: {strategy_name}")


def run_strategy(
    symbol: str,
    strategy_name: str,
    bars: list[OHLCVBar],
    slippage_bps_side: float = 10.0,
    fee_bps_side: float = 5.0,
    n_trials: int = N_TRIALS,
    forward_signals: Optional[list[dict[str, Any]]] = None,
) -> BacktestReport:
    """Dispatch a named strategy and run the full anti-overfitting audit."""
    if len(bars) < FIRST_BAR + 30:
        raise ValueError(f"{symbol} has only {len(bars)} days of prices. At least {FIRST_BAR + 30} are needed.")
    weights, regimes = strategy_signal(symbol, strategy_name, bars)
    return simulate_weights(
        symbol=symbol,
        strategy_name=strategy_name,
        bars=bars[FIRST_BAR:],
        target_weights=weights[FIRST_BAR:],
        regimes=regimes[FIRST_BAR:],
        slippage_bps_side=slippage_bps_side,
        fee_bps_side=fee_bps_side,
        n_trials=n_trials,
        periods_per_year=_periods_per_year(symbol),
        forward_signals=forward_signals,
    )
