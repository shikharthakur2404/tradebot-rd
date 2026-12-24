"""Data models for tradebot-rd quant research & paper-trading laboratory."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class OHLCVBar:
    """Single adjusted daily bar."""

    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class TradeRecord:
    """Round-trip closed trade extracted from position weight changes."""

    symbol: str
    strategy: str
    entry_date: str
    exit_date: str
    entry_price: float
    exit_price: float
    weight: float
    gross_return_pct: float
    net_return_pct: float
    friction_pct: float
    holding_days: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class StrategyMetrics:
    """Risk-adjusted performance telemetry for an equity curve."""

    total_return_pct: float
    cagr_pct: float
    ann_volatility_pct: float
    sharpe: float
    sortino: float
    calmar: float
    max_drawdown_pct: float
    exposure_pct: float
    turnover_ann: float
    trade_count: int
    win_rate_pct: float
    profit_factor: float
    dsr_prob: float
    mc_p05_cagr_pct: float
    mc_p50_cagr_pct: float
    mc_p95_max_dd_pct: float
    kelly_quarter_pct: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class GateCheck:
    """Single promotion gate evaluation."""

    name: str
    passed: bool
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class BacktestReport:
    """Full backtest, walk-forward, and anti-overfitting report."""

    symbol: str
    eu_tag: str
    strategy: str
    start_date: str
    end_date: str
    bars: int
    current_regime: str
    current_target_weight: float
    slippage_bps_side: float
    fee_bps_side: float
    full_metrics: StrategyMetrics
    is_metrics: StrategyMetrics
    oos_metrics: StrategyMetrics
    benchmark_cagr_pct: float
    benchmark_max_dd_pct: float
    benchmark_sharpe: float
    forward_days: int
    forward_return_pct: float
    forward_benchmark_return_pct: float
    promotion_gates: list[GateCheck]
    verdict: str
    dates: list[str]
    equity_curve: list[float]
    benchmark_curve: list[float]
    drawdown_curve: list[float]
    weight_curve: list[float]
    calendar_returns: dict[str, float]
    benchmark_calendar_returns: dict[str, float]
    trades: list[TradeRecord]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
