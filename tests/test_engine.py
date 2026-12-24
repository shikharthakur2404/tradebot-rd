"""Unit tests for tradebot-rd quant engine, anti-lookahead guarantees, DSR, and SQLite ledger."""

from __future__ import annotations

import math
import socket
import threading
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import numpy as np
import pytest

from tradebot_rd import OHLCVBar
from tradebot_rd.dashboard import _log_status, start_dashboard
from tradebot_rd.data import fetch_symbol_bars, parse_yahoo_chart_json
from tradebot_rd.engine import (
    FIRST_BAR,
    calendar_returns,
    compare_settings,
    forward_metrics,
    run_strategy,
    simulate_weights,
    start_date_test,
    strategy_signal,
    summarize_symbol,
)
from tradebot_rd.ledger import PaperLedger, check_last_price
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
    assert not ledger.log_signal("2026-12-21", "SPY", "regime_sma_vol", "CASH_DEFENSE", 0.0, 999.0)  # no rewriting history
    assert [s["target_weight"] for s in ledger.signals_for("spy", "regime_sma_vol")] == [1.0, 0.8]
    rows = ledger.list_signals()
    assert rows[0]["simulated_fill"] > rows[0]["ref_close"]
    csv_out = ledger.export_csv(tmp_path / "out.csv")
    assert csv_out.is_file()


def test_days_without_any_trade_are_left_out() -> None:
    quote = {"open": [10.0, 13.0], "high": [11.0, 13.0], "low": [9.0, 13.0], "close": [10.0, 13.0], "volume": [500, 0]}
    payload = {"chart": {"result": [{"timestamp": [86_400, 172_800], "indicators": {"quote": [quote]}}]}}
    assert [b.close for b in parse_yahoo_chart_json(payload)] == [10.0]
    quote["volume"] = [0, 0]  # a mutual fund never reports volume
    assert len(parse_yahoo_chart_json(payload)) == 2


def test_unfinished_session_is_left_out() -> None:
    day = 86_400
    payload = {
        "chart": {
            "result": [
                {
                    "meta": {"currentTradingPeriod": {"regular": {"start": 10 * day, "end": 11 * day - 60}}},
                    "timestamp": [9 * day, 10 * day],
                    "indicators": {"quote": [{"close": [1.0, 2.0]}]},
                }
            ]
        }
    }
    assert len(parse_yahoo_chart_json(payload, now=10.5 * day)) == 1
    assert len(parse_yahoo_chart_json(payload, now=11.5 * day)) == 2


@pytest.mark.parametrize("symbol", ["..\\..\\evil", "../evil", "SPY?x=1", ""])
def test_symbol_cannot_escape_cache_folder(symbol: str, tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        fetch_symbol_bars(symbol, cache_dir=tmp_path)


def test_forward_result_uses_logged_weights_from_the_next_day() -> None:
    bars = [OHLCVBar(f"2026-01-0{i + 1}", c, c, c, c, 1.0) for i, c in enumerate([50.0, 100.0, 110.0, 121.0, 60.5])]
    signals = [
        {"signal_date": "2026-01-02", "target_weight": 1.0},  # 01-03 not logged: the position is held
        {"signal_date": "2026-01-04", "target_weight": 0.0},
    ]
    paper, hold = forward_metrics(bars, signals, friction_unit=0.0)
    assert paper.total_return_pct == 21.0  # +10% twice, out before the crash, nothing from before the first log
    assert hold.total_return_pct == -39.5
    assert forward_metrics(bars, [], friction_unit=0.0)[0].total_return_pct == 0


def test_calendar_returns_compound_within_each_month_and_year() -> None:
    dates = ["2025-12-30", "2025-12-31", "2026-01-02", "2026-02-02"]
    got = calendar_returns(dates, np.array([0.1, 0.1, -0.5, 1.0]))
    assert got == {"2025-12": 21.0, "2025": 21.0, "2026-01": -50.0, "2026": 0.0, "2026-02": 100.0}


def test_overview_agrees_with_the_full_report() -> None:
    bars = _make_synthetic_bars(400)
    row = summarize_symbol("EUNL.DE", bars)
    rep = run_strategy("EUNL.DE", "sma_crossover", bars)
    assert row["strategies"]["sma_crossover"] == {"weight": rep.current_target_weight, "cagr_pct": rep.full_metrics.cagr_pct}
    assert row["hold_cagr_pct"] == rep.benchmark_cagr_pct


def test_rule_and_holding_start_on_the_same_day() -> None:
    bars = _make_synthetic_bars(400)
    rep = run_strategy("EUNL.DE", "regime_sma_vol", bars)
    assert rep.start_date == bars[FIRST_BAR].date
    assert rep.benchmark_curve[-1] == round(bars[-1].close / bars[FIRST_BAR].close, 4)
    with pytest.raises(ValueError, match="days of prices"):
        run_strategy("NEW.DE", "regime_sma_vol", bars[:150])


def test_start_date_test_covers_every_window() -> None:
    rule, hold = np.array([1.0, 1.0, 1.2, 1.2]), np.array([1.0, 2.0, 1.0, 3.0])
    assert start_date_test(rule, hold, periods_per_year=1)[0] == {
        "years": 1, "rule_ahead_pct": 33.3, "rule_worst_pct": 0.0, "hold_worst_pct": -50.0,
    }
    assert [r["years"] for r in start_date_test(rule, hold, periods_per_year=1)] == [1, 3]


def test_nearby_settings_are_compared_over_the_same_days() -> None:
    bars = _make_synthetic_bars(700)
    got = compare_settings("EUNL.DE", "sma_crossover", bars, friction_unit=0.0015)
    weights, regimes = strategy_signal("EUNL.DE", "sma_crossover", bars)
    want = simulate_weights("EUNL.DE", "sma_crossover", bars[299:], weights[299:], regimes[299:])
    assert [r["days"] for r in got["rows"]] == [100, 150, 200, 250, 300]
    assert got["rows"][2]["cagr_pct"] == want.full_metrics.cagr_pct
    assert got["hold_cagr_pct"] == want.benchmark_cagr_pct


def test_dashboard_starts_and_reports_errors(tmp_path: Path) -> None:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    threading.Thread(target=start_dashboard, args=(tmp_path, port, False), daemon=True).start()
    url, page = f"http://127.0.0.1:{port}", ""
    for _ in range(100):
        try:
            page = urlopen(url, timeout=5).read().decode("utf-8")
            break
        except URLError:
            time.sleep(0.1)
    assert "Tradebot lab" in page
    for path, host, message in [
        ("/api/backtest?symbol=../evil", "localhost", "Invalid symbol"),
        ("/api/backtest?slippage=nan", "127.0.0.1", "Slippage must be"),
        ("/api/overview", "evil.example", "Open the lab at"),  # DNS rebinding
    ]:
        with pytest.raises(HTTPError) as err:
            urlopen(Request(url + path, headers={"Host": host}), timeout=5)
        assert message in err.value.read().decode("utf-8")
    with pytest.raises(RuntimeError, match="in use"):
        start_dashboard(tmp_path, port, False)


def test_backup_is_never_replaced_by_a_log_that_lost_days(tmp_path: Path) -> None:
    log, copy = PaperLedger(tmp_path / "log.db"), tmp_path / "safe" / "copy.db"
    log.log_signal("2026-01-02", "SPY", "sma_crossover", "RISK_ON", 1.0, 100.0)
    assert log.backup(copy)
    log.log_signal("2026-01-05", "SPY", "sma_crossover", "RISK_ON", 1.0, 101.0)
    assert log.backup(copy) and len(PaperLedger(copy).list_signals()) == 2
    fresh = PaperLedger(tmp_path / "new.db")
    fresh.log_signal("2026-01-06", "SPY", "sma_crossover", "RISK_ON", 1.0, 102.0)
    assert not fresh.backup(copy) and len(PaperLedger(copy).list_signals()) == 2


def test_false_last_price_is_refused() -> None:
    bars = _make_synthetic_bars(100)
    check_last_price(bars)
    false_close = bars[-1].close * 1.13
    with pytest.raises(ValueError, match="was not logged"):
        check_last_price([*bars[:-1], OHLCVBar(bars[-1].date, false_close, false_close, false_close, false_close, 1.0)])


def test_log_status_shows_when_the_backup_holds_more(tmp_path: Path) -> None:
    log, copy = PaperLedger(tmp_path / "log.db"), tmp_path / "copy.db"
    assert _log_status(log, copy) == {"last": None, "days": 0, "rows": 0, "backup_rows": 0}
    assert not copy.exists()  # looking must not create an empty backup
    for symbol in ("SPY", "QQQ"):
        log.log_signal("2026-01-02", symbol, "sma_crossover", "RISK_ON", 1.0, 100.0)
    log.backup(copy)
    assert _log_status(log, copy) == {"last": "2026-01-02", "days": 1, "rows": 2, "backup_rows": 2}
    assert _log_status(PaperLedger(tmp_path / "new.db"), copy)["backup_rows"] == 2
