"""Unit tests for tradebot-rd quant engine, anti-lookahead guarantees, DSR, and SQLite ledger."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from tradebot_rd import OHLCVBar
from tradebot_rd.data import parse_yahoo_chart_json
from tradebot_rd.engine import run_strategy, simulate_weights
from tradebot_rd.ledger import PaperLedger
from tradebot_rd.stats import deflated_sharpe_ratio, monte_carlo_bootstrap


def _make_synthetic_bars(n: int = 400, drift: float = 0.0005, vol: float = 0.01) -> list[OHLCVBar]:
    rng = np.random.default_rng(7)
    price = 100.0
    bars: list[OHLCVBar] = []
    for i in range(n):
        ret = drift + vol * float(rng.standard_normal())
        price = max(1.0, price * math.exp(ret))
        bars.append(
            OHLCVBar(
                date=f"2024-{(i // 30 % 12) + 1:02d}-{(i % 28) + 1:02d}-{i:04d}",
                open=round(price * 0.998, 4),
                high=round(price * 1.008, 4),
                low=round(price * 0.992, 4),
                close=round(price, 4),
                volume=100000.0,
            )
        )
    return bars


def test_parse_yahoo_chart_json() -> None:
    payload = {
        "chart": {
            "result": [
                {
                    "timestamp": [1700000000, 1700086400],
                    "indicators": {
                        "quote": [{"open": [100.0, 101.0], "high": [102.0, 103.0], "low": [99.0, 100.0], "close": [101.0, 102.0], "volume": [1000, 2000]}],
                        "adjclose": [{"adjclose": [50.5, 51.0]}],
                    },
                }
            ]
        }
    }
    bars = parse_yahoo_chart_json(payload)
    assert len(bars) == 2
    assert bars[0].close == 50.5
    assert bars[1].open == 50.5  # scaled by 0.5 split ratio


def test_zero_lookahead_execution_lag() -> None:
    bars = _make_synthetic_bars(100, drift=0.0, vol=0.01)
    # Signal flips to 1.0 ONLY on the final bar -> must NOT capture the final bar's return.
    weights = np.zeros(len(bars), dtype=float)
    weights[-1] = 1.0
    rep = simulate_weights("TEST", "lag_test", bars, weights, ["CASH"] * 99 + ["LONG"], slippage_bps_side=0.0, fee_bps_side=0.0)
    assert rep.full_metrics.total_return_pct == 0.0
    assert rep.current_target_weight == 1.0


def test_friction_monotonically_reduces_return() -> None:
    bars = _make_synthetic_bars(320, drift=0.0004, vol=0.012)
    low_f = run_strategy("SPY", "sma_crossover", bars, slippage_bps_side=0.0, fee_bps_side=0.0)
    high_f = run_strategy("SPY", "sma_crossover", bars, slippage_bps_side=25.0, fee_bps_side=10.0)
    assert high_f.full_metrics.total_return_pct <= low_f.full_metrics.total_return_pct


def test_dsr_penalizes_multiple_trials() -> None:
    rng = np.random.default_rng(1)
    rets = rng.normal(0.0006, 0.01, size=500)
    dsr_1 = deflated_sharpe_ratio(rets, n_trials=1)
    dsr_100 = deflated_sharpe_ratio(rets, n_trials=100)
    assert 0.0 <= dsr_100 < dsr_1 <= 1.0


def test_monte_carlo_and_sqlite_ledger(tmp_path: Path) -> None:
    rng = np.random.default_rng(9)
    rets = rng.normal(0.0004, 0.01, size=300)
    p05, p50, p95_dd = monte_carlo_bootstrap(rets, n_sims=400, seed=42)
    assert p05 <= p50
    assert p95_dd <= 0.0

    ledger = PaperLedger(tmp_path / "paper.db")
    ledger.log_signal("2026-12-20", "SPY", "regime_sma_vol", "RISK_ON", 1.0, 600.0, slippage_bps=10.0)
    ledger.log_signal("2026-12-21", "SPY", "regime_sma_vol", "RISK_ON", 0.8, 605.0, slippage_bps=10.0)
    assert ledger.unique_forward_days("SPY", "regime_sma_vol") == 2
    rows = ledger.list_signals()
    assert rows[0]["simulated_fill"] > rows[0]["ref_close"]
    csv_out = ledger.export_csv(tmp_path / "out.csv")
    assert csv_out.is_file()
