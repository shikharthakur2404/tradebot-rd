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
from tradebot_rd.engine import N_TRIALS, STRATEGIES, run_strategy
from tradebot_rd.ledger import BACKUP_PATH, PaperLedger, log_today
from tradebot_rd.stats import compute_metrics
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
    strats = STRATEGIES if args.strategy == "all" else [args.strategy]
    reports = [
        run_strategy(
            symbol=args.symbol,
            strategy_name=st,
            bars=bars,
            slippage_bps_side=args.slippage,
            fee_bps_side=args.fee,
            forward_signals=ledger.signals_for(args.symbol, st),
        )
        for st in strats
    ]
    first = reports[0]
    print(f"=== {first.symbol} ({first.start_date} .. {first.end_date}, {first.bars} bars) | slip={args.slippage}bps fee={args.fee}bps ===")
    print(f"{'Strategy':24s} {'CAGR%':>7s} {'MaxDD%':>8s} {'Sharpe':>7s} {'OOS%':>7s} {'DSR':>6s} {'MC95DD':>8s}  Regime / Verdict")
    for rep in reports:
        fm, om = rep.full_metrics, rep.oos_metrics
        print(
            f"{rep.strategy:24s} {fm.cagr_pct:7.2f} {fm.max_drawdown_pct:8.2f} {fm.sharpe:7.2f} "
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
    risk_syms = ["SXR8.DE", "SXRV.DE", "EUNL.DE"]
    def_sym = "4GLD.DE"
    lookback = 126
    raw = {s: fetch_symbol_bars(s, cache_dir=cache_dir, range_str=args.range) for s in [*risk_syms, def_sym]}
    dates, aligned = align_bars_by_date(raw)
    closes = {s: np.array([b.close for b in aligned[s]], dtype=float) for s in aligned}
    w_map = compute_dual_momentum_weights(closes, risk_assets=risk_syms, defensive_asset=def_sym, lookback=lookback, rebalance_every=21)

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

    # Compare from the first day a signal exists, so neither side gets a head start.
    bench = closes["SXR8.DE"][lookback:]
    bench_rets = np.concatenate(([0.0], bench[1:] / bench[:-1] - 1.0))
    ones = np.ones(len(bench))
    pm = compute_metrics(port_rets[lookback:], ones, [], n_trials=N_TRIALS)
    bm = compute_metrics(bench_rets, ones, [], run_mc=False)
    current_alloc = {s: round(float(w_map[s][-1]), 2) for s in closes if w_map[s][-1] > 0}
    print(f"=== Dual Momentum Rotation ({dates[lookback]} .. {dates[-1]}, {len(bench)} aligned bars, EUR) ===")
    print(f"  Portfolio   : CAGR={pm.cagr_pct:6.2f}% | MaxDD={pm.max_drawdown_pct:6.2f}% | Sharpe={pm.sharpe:.2f} | DSR={pm.dsr_prob:.3f}")
    print(f"  SXR8.DE B&H : CAGR={bm.cagr_pct:6.2f}% | MaxDD={bm.max_drawdown_pct:6.2f}% | Sharpe={bm.sharpe:.2f}")
    print(f"  Active sleeve today: {current_alloc}")
    return 0


def _cmd_paper_step(args: argparse.Namespace) -> int:
    root = _project_root()
    ledger = PaperLedger(root / "data" / "paper_ledger.db")
    failed = 0
    for sym in [args.symbol] if args.symbol else DEFAULT_UNIVERSE:
        for st in [args.strategy] if args.strategy else STRATEGIES[1:]:
            try:
                is_new, row = log_today(ledger, root / "data" / "cache", sym, st, args.slippage)
            except (RuntimeError, ValueError) as exc:  # one bad symbol must not cost the others their day
                print(f"  {sym}: {exc}", file=sys.stderr)
                failed = 1
                break
            days = len(ledger.signals_for(sym, st))
            print(
                f"  {row['signal_date']} {row['symbol']:8s} {st:22s} {row['regime']:13s} w={row['target_weight']:.1f}x "
                f"({days}/90 days){'' if is_new else ' already logged'}"
            )
    print(f"Ledger -> {ledger.export_csv(root / 'reports' / 'paper_ledger.csv')}")
    if not ledger.backup(BACKUP_PATH):
        print(
            "WARNING: the backup holds logged days that this log has lost, so the backup was left alone.\n"
            f"  To restore them, close the lab and copy {BACKUP_PATH}\n  over {ledger.db_path}",
            file=sys.stderr,
        )
        return 1
    print(f"Backup -> {BACKUP_PATH}")
    return failed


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

    pb = sub.add_parser("backtest", help="Run friction-aware backtests + out-of-sample split + DSR + Monte Carlo.")
    pb.add_argument("--symbol", default="SXR8.DE")
    pb.add_argument("--strategy", default="all", choices=["all", *STRATEGIES])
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

    pp = sub.add_parser("paper-step", help="Log the latest daily paper signals (default: every symbol and strategy).")
    pp.add_argument("--symbol")
    pp.add_argument("--strategy", choices=STRATEGIES)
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
    try:
        return int(args.func(args))
    except (RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
