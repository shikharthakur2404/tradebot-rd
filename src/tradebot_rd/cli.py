"""Unified CLI for tradebot-rd quant backtesting & paper-trading R&D lab."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

import numpy as np

from tradebot_rd.dashboard import start_dashboard
from tradebot_rd.data import DEFAULT_UNIVERSE, align_bars_by_date, fetch_symbol_bars
from tradebot_rd.engine import run_strategy, simulate_weights
from tradebot_rd.ledger import PaperLedger
from tradebot_rd.strategies import compute_dual_momentum_weights


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _cmd_fetch(args: argparse.Namespace) -> int:
    root = _project_root()
    cache_dir = root / "data" / "cache"
    symbols = [s.strip().upper() for s in args.symbols.split(",")] if args.symbols else list(DEFAULT_UNIVERSE)
    for sym in symbols:
        bars = fetch_symbol_bars(sym, cache_dir=cache_dir, range_str=args.range, force_refresh=args.force)
        print(f"  {sym:10s} -> {len(bars):5d} bars ({bars[0].date} .. {bars[-1].date}) | last={bars[-1].close:.2f}")
    return 0


def _cmd_backtest(args: argparse.Namespace) -> int:
    root = _project_root()
    cache_dir = root / "data" / "cache"
    ledger = PaperLedger(root / "data" / "paper_ledger.db")
    bars = fetch_symbol_bars(args.symbol, cache_dir=cache_dir, range_str=args.range)
    strats = (
        ["buy_and_hold", "regime_sma_vol", "donchian_breakout_atr", "sma_crossover"]
        if args.strategy == "all"
        else [args.strategy]
    )
    print(f"=== {args.symbol.upper()} ({bars[0].date} .. {bars[-1].date}, {len(bars)} bars) | slip={args.slippage}bps fee={args.fee}bps ===")
    print(f"{'Strategy':24s} {'CAGR%':>7s} {'MaxDD%':>8s} {'Sharpe':>7s} {'OOS%':>7s} {'DSR':>6s} {'MC95DD':>8s}  Regime / Verdict")
    reports = []
    for st in strats:
        days = ledger.unique_forward_days(args.symbol, st)
        rep = run_strategy(
            symbol=args.symbol,
            strategy_name=st,
            bars=bars,
            slippage_bps_side=args.slippage,
            fee_bps_side=args.fee,
            n_trials=len(strats) * 3,
            live_paper_days=days,
        )
        reports.append(rep)
        fm, om = rep.full_metrics, rep.oos_metrics
        print(
            f"{st:24s} {fm.cagr_pct:7.2f} {fm.max_drawdown_pct:8.2f} {fm.sharpe:7.2f} "
            f"{om.total_return_pct:7.2f} {fm.dsr_prob:6.3f} {fm.mc_p95_max_dd_pct:8.2f}  "
            f"{rep.current_regime} ({rep.current_target_weight:.1f}x) | {rep.verdict}"
        )
    if args.save_json:
        out_path = root / "reports" / f"{args.symbol.upper()}_report.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps([r.to_dict() for r in reports], indent=2), encoding="utf-8")
        print(f"Saved report -> {out_path}")
    return 0


def _cmd_rotate(args: argparse.Namespace) -> int:
    root = _project_root()
    cache_dir = root / "data" / "cache"
    risk_syms = ["SPY", "QQQ", "EUNL.DE"]
    def_sym = "GLD"
    raw = {s: fetch_symbol_bars(s, cache_dir=cache_dir, range_str=args.range) for s in [*risk_syms, def_sym]}
    dates, aligned = align_bars_by_date(raw)
    closes = {s: np.array([b.close for b in aligned[s]], dtype=float) for s in aligned}
    w_map = compute_dual_momentum_weights(closes, risk_assets=risk_syms, defensive_asset=def_sym, lookback=126, rebalance_every=21)

    # Compute portfolio daily net return across rotated sleeve.
    n = len(dates)
    port_rets = np.zeros(n, dtype=float)
    prev_w = {s: 0.0 for s in closes}
    fric_unit = (args.slippage + args.fee) / 10_000.0
    for i in range(1, n):
        day_ret = 0.0
        turn = 0.0
        for s in closes:
            exec_w = float(w_map[s][i - 1])
            r = (closes[s][i] / closes[s][i - 1]) - 1.0
            day_ret += exec_w * r
            turn += abs(exec_w - prev_w[s])
            prev_w[s] = exec_w
        port_rets[i] = day_ret - turn * fric_unit

    synthetic_bars = aligned["SPY"]
    # Build equity proxy bars to reuse full DSR/Monte Carlo/OOS audit.
    eq = np.cumprod(1.0 + port_rets)
    from tradebot_rd import OHLCVBar
    eq_bars = [
        OHLCVBar(dates[i], float(eq[i]), float(eq[i]), float(eq[i]), float(eq[i]), 1.0)
        for i in range(n)
    ]
    current_alloc = {s: round(float(w_map[s][-1]), 2) for s in closes if w_map[s][-1] > 0}
    rep = simulate_weights(
        symbol="DUAL_MOM_PORTFOLIO",
        strategy_name="dual_momentum_rotation",
        bars=eq_bars,
        target_weights=np.ones(n, dtype=float),
        regimes=[f"HOLD_{list(current_alloc.keys())[0] if current_alloc else 'CASH'}"] * n,
        slippage_bps_side=0.0,
        fee_bps_side=0.0,
        n_trials=4,
    )
    spy_eq = np.cumprod(np.concatenate(([1.0], (closes["SPY"][1:] / closes["SPY"][:-1]))))
    years = max(0.1, n / 252.0)
    spy_cagr = ((float(spy_eq[-1]) ** (1.0 / years)) - 1.0) * 100.0
    spy_dd = float(np.min((spy_eq / np.maximum.accumulate(spy_eq)) - 1.0)) * 100.0
    print(f"=== Dual Momentum Rotation ({dates[0]} .. {dates[-1]}, {n} aligned bars) ===")
    print(f"  Portfolio : CAGR={rep.full_metrics.cagr_pct:6.2f}% | MaxDD={rep.full_metrics.max_drawdown_pct:6.2f}% | Sharpe={rep.full_metrics.sharpe:.2f} | DSR={rep.full_metrics.dsr_prob:.3f}")
    print(f"  SPY B&H   : CAGR={spy_cagr:6.2f}% | MaxDD={spy_dd:6.2f}%")
    print(f"  Active sleeve today: {current_alloc}")
    _ = synthetic_bars
    return 0


def _cmd_paper_step(args: argparse.Namespace) -> int:
    root = _project_root()
    cache_dir = root / "data" / "cache"
    ledger = PaperLedger(root / "data" / "paper_ledger.db")
    bars = fetch_symbol_bars(args.symbol, cache_dir=cache_dir, range_str="10y")
    rep = run_strategy(args.symbol, args.strategy, bars)
    last = bars[-1]
    ledger.log_signal(
        signal_date=last.date,
        symbol=args.symbol,
        strategy=args.strategy,
        regime=rep.current_regime,
        target_weight=rep.current_target_weight,
        ref_close=last.close,
        slippage_bps=args.slippage,
    )
    csv_path = ledger.export_csv(root / "reports" / "paper_ledger.csv")
    days = ledger.unique_forward_days(args.symbol, args.strategy)
    print(f"Logged {last.date} {args.symbol.upper()} [{rep.current_regime}] w={rep.current_target_weight:.1f}x ({days}/90 forward days) -> {csv_path}")
    return 0


def _cmd_dashboard(args: argparse.Namespace) -> int:
    start_dashboard(root=_project_root(), port=args.port, open_browser=not args.no_browser)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tradebot", description="Zero-cost paper-only quant R&D lab.")
    sub = parser.add_subparsers(dest="command", required=True)

    pf = sub.add_parser("fetch", help="Download real Yahoo Finance OHLCV history into local cache.")
    pf.add_argument("--symbols", help="Comma-separated tickers.")
    pf.add_argument("--range", default="10y")
    pf.add_argument("--force", action="store_true")
    pf.set_defaults(func=_cmd_fetch)

    pb = sub.add_parser("backtest", help="Run friction-aware backtests + WFO + DSR + Monte Carlo.")
    pb.add_argument("--symbol", default="SPY")
    pb.add_argument("--strategy", default="all")
    pb.add_argument("--range", default="10y")
    pb.add_argument("--slippage", type=float, default=10.0)
    pb.add_argument("--fee", type=float, default=5.0)
    pb.add_argument("--save-json", action="store_true")
    pb.set_defaults(func=_cmd_backtest)

    pr = sub.add_parser("rotate", help="Run Dual Momentum multi-asset rotation audit.")
    pr.add_argument("--range", default="10y")
    pr.add_argument("--slippage", type=float, default=10.0)
    pr.add_argument("--fee", type=float, default=5.0)
    pr.set_defaults(func=_cmd_rotate)

    pp = sub.add_parser("paper-step", help="Log latest daily paper signal to SQLite ledger.")
    pp.add_argument("--symbol", default="SPY")
    pp.add_argument("--strategy", default="regime_sma_vol")
    pp.add_argument("--slippage", type=float, default=10.0)
    pp.set_defaults(func=_cmd_paper_step)

    pd = sub.add_parser("dashboard", help="Launch local web dashboard (http://127.0.0.1:8788).")
    pd.add_argument("--port", type=int, default=8788)
    pd.add_argument("--no-browser", action="store_true")
    pd.set_defaults(func=_cmd_dashboard)
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
