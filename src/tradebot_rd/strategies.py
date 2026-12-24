"""Pure-NumPy point-in-time trading strategies (ZERO look-ahead bias).

Every function computes target position weights using information strictly available
at the close of day t-1 (already lagged via shift-1 inside engine.py).
"""

from __future__ import annotations

import numpy as np


def rolling_sma(prices: np.ndarray, window: int) -> np.ndarray:
    """Simple moving average with NaN warmup for indices < window - 1."""
    out = np.full_like(prices, np.nan, dtype=float)
    if len(prices) < window or window <= 0:
        return out
    csum = np.cumsum(prices, dtype=float)
    csum[window:] = csum[window:] - csum[:-window]
    out[window - 1 :] = csum[window - 1 :] / window
    return out


def ewma_annualized_vol(returns: np.ndarray, span: int = 20, periods_per_year: int = 252) -> np.ndarray:
    """EWMA annualized realized volatility."""
    alpha = 2.0 / (span + 1.0)
    var = np.zeros_like(returns, dtype=float)
    seed_n = min(len(returns), span)
    init_var = float(np.var(returns[:seed_n])) if seed_n > 1 else 0.0001
    prev = max(init_var, 1e-8)
    for i, r in enumerate(returns):
        prev = (1.0 - alpha) * prev + alpha * (r * r)
        var[i] = prev
    return np.sqrt(var * periods_per_year)


def compute_atr(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray, window: int = 14) -> np.ndarray:
    """Wilder-style rolling Average True Range."""
    n = len(closes)
    tr = np.zeros(n, dtype=float)
    tr[0] = max(0.0, highs[0] - lows[0])
    for i in range(1, n):
        tr[i] = max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i - 1]),
            abs(lows[i] - closes[i - 1]),
        )
    return rolling_sma(tr, window)


def strategy_buy_and_hold(closes: np.ndarray) -> np.ndarray:
    """Always 100% long baseline benchmark."""
    return np.ones(len(closes), dtype=float)


def strategy_regime_sma_vol(
    closes: np.ndarray,
    sma_window: int = 200,
    target_vol: float = 0.14,
    vol_span: int = 20,
    max_weight: float = 1.0,
    periods_per_year: int = 252,
) -> tuple[np.ndarray, list[str]]:
    """Crash-defensive trend filter + EWMA volatility targeting (long/cash only).

    Goes to 0% cash whenever close <= SMA(sma_window), and scales position size down
    during volatility spikes (e.g. COVID 2020, 2022 bear market).
    """
    n = len(closes)
    rets = np.zeros(n, dtype=float)
    rets[1:] = (closes[1:] / closes[:-1]) - 1.0
    sma = rolling_sma(closes, sma_window)
    vol = ewma_annualized_vol(rets, span=vol_span, periods_per_year=periods_per_year)

    weights = np.zeros(n, dtype=float)
    regimes: list[str] = []
    for i in range(n):
        if np.isnan(sma[i]):
            weights[i] = 0.0
            regimes.append("WARMUP")
            continue
        if closes[i] <= sma[i]:
            weights[i] = 0.0
            regimes.append("CASH_DEFENSE")
            continue
        raw_w = target_vol / max(vol[i], 0.04)
        w = float(np.clip(raw_w, 0.0, max_weight))
        # Quantize slightly (10% buckets) to suppress noisy daily rebalancing turnover.
        w_bucket = round(w * 10.0) / 10.0
        weights[i] = w_bucket
        regimes.append("RISK_ON" if w_bucket >= 0.8 else "VOL_REDUCED")
    return weights, regimes


def strategy_donchian_breakout_atr(
    highs: np.ndarray,
    lows: np.ndarray,
    closes: np.ndarray,
    entry_window: int = 55,
    exit_window: int = 20,
    atr_window: int = 20,
    risk_per_trade: float = 0.015,
    atr_stop_mult: float = 2.5,
    max_weight: float = 1.0,
) -> tuple[np.ndarray, list[str]]:
    """Classic low-frequency Turtle breakout with ATR trailing stop & vol sizing."""
    n = len(closes)
    atr = compute_atr(highs, lows, closes, window=atr_window)
    weights = np.zeros(n, dtype=float)
    regimes: list[str] = []
    in_pos = False
    pos_w = 0.0
    trail_stop = 0.0

    for i in range(n):
        if i < max(entry_window, exit_window, atr_window) + 1 or np.isnan(atr[i]):
            weights[i] = 0.0
            regimes.append("WARMUP")
            continue
        prev_high = float(np.max(highs[i - entry_window : i]))
        prev_low = float(np.min(lows[i - exit_window : i]))
        if not in_pos:
            if closes[i] > prev_high:
                stop_dist_pct = max((atr_stop_mult * atr[i]) / closes[i], 0.02)
                pos_w = float(np.clip(round((risk_per_trade / stop_dist_pct) * 10.0) / 10.0, 0.1, max_weight))
                trail_stop = closes[i] - atr_stop_mult * atr[i]
                in_pos = True
        else:
            trail_stop = max(trail_stop, closes[i] - atr_stop_mult * atr[i])
            if closes[i] < prev_low or closes[i] < trail_stop:
                in_pos = False
                pos_w = 0.0
        weights[i] = pos_w if in_pos else 0.0
        regimes.append("BREAKOUT_LONG" if in_pos else "CASH_FLAT")
    return weights, regimes


def strategy_sma_crossover(
    closes: np.ndarray,
    fast_window: int = 50,
    slow_window: int = 200,
) -> tuple[np.ndarray, list[str]]:
    """Simple Golden/Death Cross trend baseline (long/cash)."""
    fast = rolling_sma(closes, fast_window)
    slow = rolling_sma(closes, slow_window)
    weights = np.zeros(len(closes), dtype=float)
    regimes: list[str] = []
    for i in range(len(closes)):
        if np.isnan(slow[i]):
            weights[i] = 0.0
            regimes.append("WARMUP")
        elif fast[i] > slow[i]:
            weights[i] = 1.0
            regimes.append("RISK_ON")
        else:
            weights[i] = 0.0
            regimes.append("CASH_DEFENSE")
    return weights, regimes


def compute_dual_momentum_weights(
    close_matrix: dict[str, np.ndarray],
    risk_assets: list[str],
    defensive_asset: str,
    lookback: int = 126,
    rebalance_every: int = 21,
) -> dict[str, np.ndarray]:
    """Monthly dual-momentum rotation: pick strongest positive-return risk asset or rotate defensive."""
    n = len(next(iter(close_matrix.values())))
    weights = {sym: np.zeros(n, dtype=float) for sym in close_matrix}
    current_pick = defensive_asset

    for i in range(n):
        if i < lookback:
            weights[defensive_asset][i] = 0.0
            continue
        if (i - lookback) % rebalance_every == 0:
            best_sym = defensive_asset
            best_mom = 0.0
            for sym in risk_assets:
                px_now = close_matrix[sym][i]
                px_prev = close_matrix[sym][i - lookback]
                if px_prev <= 0:
                    continue
                mom = (px_now / px_prev) - 1.0
                if mom > best_mom:
                    best_mom = mom
                    best_sym = sym
            current_pick = best_sym
        weights[current_pick][i] = 1.0
    return weights
