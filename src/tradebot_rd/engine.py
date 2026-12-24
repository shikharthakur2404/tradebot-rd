"""Friction-aware, ZERO look-ahead backtesting engine with trade extraction."""

from __future__ import annotations

import numpy as np

from tradebot_rd import BacktestReport, OHLCVBar, TradeRecord
from tradebot_rd.data import eu_tag
from tradebot_rd.stats import compute_drawdown_curve, compute_metrics, evaluate_promotion_gates
from tradebot_rd.strategies import (
    strategy_buy_and_hold,
    strategy_donchian_breakout_atr,
    strategy_regime_sma_vol,
    strategy_sma_crossover,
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
    live_paper_days: int = 0,
) -> BacktestReport:
    """Apply strict 1-bar execution lag + slippage/fees + IS/OOS walk-forward audit."""
    if len(bars) < 30:
        raise ValueError(f"Need at least 30 daily bars for {symbol}, got {len(bars)}.")

    dates = [b.date for b in bars]
    closes = np.array([b.close for b in bars], dtype=float)
    asset_rets = np.zeros(len(closes), dtype=float)
    asset_rets[1:] = (closes[1:] / closes[:-1]) - 1.0

    # CRITICAL ANTI-LOOKAHEAD: signal computed at close t-1 executes for return on day t.
    exec_weights = np.zeros(len(closes), dtype=float)
    exec_weights[1:] = target_weights[:-1]

    friction_unit = (slippage_bps_side + fee_bps_side) / 10_000.0
    turnover = np.abs(np.diff(np.concatenate(([0.0], exec_weights))))
    net_rets = (exec_weights * asset_rets) - (turnover * friction_unit)

    bench_weights = np.ones(len(closes), dtype=float)
    bench_rets = asset_rets.copy()
    bench_rets[0] = 0.0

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

    gates, verdict = evaluate_promotion_gates(
        full_m=full_m,
        oos_m=oos_m,
        bench_sharpe=bench_oos.sharpe,
        bench_max_dd=bench_oos.max_drawdown_pct,
        live_paper_days=live_paper_days,
    )

    eq_curve = np.cumprod(1.0 + net_rets)
    b_curve = np.cumprod(1.0 + bench_rets)
    dd_curve = compute_drawdown_curve(eq_curve) * 100.0

    # Downsample chart arrays only if > 1500 bars for snappy dashboard SVG rendering.
    step = max(1, len(dates) // 500)
    idx_slice = list(range(0, len(dates), step))
    if idx_slice[-1] != len(dates) - 1:
        idx_slice.append(len(dates) - 1)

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
        promotion_gates=gates,
        verdict=verdict,
        dates=[dates[i] for i in idx_slice],
        equity_curve=[round(float(eq_curve[i]), 4) for i in idx_slice],
        benchmark_curve=[round(float(b_curve[i]), 4) for i in idx_slice],
        drawdown_curve=[round(float(dd_curve[i]), 2) for i in idx_slice],
        trades=trades[-40:],
    )


def run_strategy(
    symbol: str,
    strategy_name: str,
    bars: list[OHLCVBar],
    slippage_bps_side: float = 10.0,
    fee_bps_side: float = 5.0,
    n_trials: int = 1,
    live_paper_days: int = 0,
) -> BacktestReport:
    """Dispatch a named strategy and run full walk-forward anti-overfitting audit."""
    highs = np.array([b.high for b in bars], dtype=float)
    lows = np.array([b.low for b in bars], dtype=float)
    closes = np.array([b.close for b in bars], dtype=float)
    periods = 365 if symbol.upper().endswith("-USD") else 252

    if strategy_name == "buy_and_hold":
        weights = strategy_buy_and_hold(closes)
        regimes = ["ALWAYS_LONG"] * len(closes)
    elif strategy_name == "regime_sma_vol":
        weights, regimes = strategy_regime_sma_vol(closes, periods_per_year=periods)
    elif strategy_name == "donchian_breakout_atr":
        weights, regimes = strategy_donchian_breakout_atr(highs, lows, closes)
    elif strategy_name == "sma_crossover":
        weights, regimes = strategy_sma_crossover(closes)
    else:
        raise ValueError(f"Unknown strategy: {strategy_name}")

    return simulate_weights(
        symbol=symbol,
        strategy_name=strategy_name,
        bars=bars,
        target_weights=weights,
        regimes=regimes,
        slippage_bps_side=slippage_bps_side,
        fee_bps_side=fee_bps_side,
        n_trials=n_trials,
        periods_per_year=periods,
        live_paper_days=live_paper_days,
    )
