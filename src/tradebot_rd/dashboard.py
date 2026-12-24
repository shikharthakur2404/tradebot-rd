"""Zero-dependency local dashboard for tradebot-rd (http://127.0.0.1:8788)."""

from __future__ import annotations

import json
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import numpy as np

from tradebot_rd.data import DEFAULT_UNIVERSE, fetch_symbol_bars
from tradebot_rd.engine import SETTINGS, compare_settings, run_strategy, start_date_test, summarize_symbol
from tradebot_rd.ledger import PaperLedger, log_today

_PAGE = Path(__file__).with_name("dashboard.html")


def _overview(cache_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for symbol in DEFAULT_UNIVERSE:
        try:
            rows.append(summarize_symbol(symbol, fetch_symbol_bars(symbol, cache_dir=cache_dir)))
        except (RuntimeError, ValueError) as exc:  # one bad download must not hide the others
            rows.append({"symbol": symbol, "error": str(exc)})
    return rows


def start_dashboard(root: Path, port: int = 8788, open_browser: bool = True) -> None:
    cache_dir = root / "data" / "cache"
    ledger = PaperLedger(root / "data" / "paper_ledger.db")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            self._send(code, "application/json", json.dumps(payload, ensure_ascii=False).encode("utf-8"))

        def _send(self, code: int, mime: str, raw: bytes) -> None:
            self.send_response(code)
            self.send_header("Content-Type", f"{mime}; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path in {"/", "/index.html"}:
                self._send(200, "text/html", _PAGE.read_bytes())
                return
            qs = urllib.parse.parse_qs(parsed.query)
            sym = qs.get("symbol", ["EUNL.DE"])[0]
            strat = qs.get("strategy", ["regime_sma_vol"])[0]
            try:
                if parsed.path == "/api/overview":
                    self._send_json(200, {"rows": _overview(cache_dir), "last_logged": [r["signal_date"] for r in ledger.list_signals(1)]})
                elif parsed.path == "/api/backtest":
                    slip = float(qs.get("slippage", ["10"])[0])
                    bars = fetch_symbol_bars(sym, cache_dir=cache_dir)
                    signals = ledger.signals_for(sym, strat)
                    report = run_strategy(sym, strat, bars, slippage_bps_side=slip, forward_signals=signals)
                    periods = 365 if report.symbol.endswith("-USD") else 252
                    starts = start_date_test(np.array(report.equity_curve), np.array(report.benchmark_curve), periods)
                    friction = (slip + report.fee_bps_side) / 10_000.0
                    settings = compare_settings(sym, strat, bars, friction) if strat in SETTINGS else None
                    extra = {"signals": signals, "start_dates": starts, "settings": settings}
                    self._send_json(200, {**report.to_dict(), **extra})
                else:
                    self._send_json(404, {"error": "Not found"})
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/api/paper-step":
                # Requiring JSON makes browsers block other websites from posting here.
                if self.headers.get("Content-Type") != "application/json":
                    self._send_json(415, {"error": "Expected application/json"})
                    return
                try:
                    body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
                    is_new, row = log_today(ledger, cache_dir, str(body["symbol"]), str(body["strategy"]))
                    self._send_json(200, {"is_new": is_new, "row": row})
                except Exception as exc:
                    self._send_json(500, {"error": str(exc)})
                return
            self._send_json(404, {"error": "Not found"})

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}"
    print(f"Tradebot R&D Lab running at {url} (Paper Trading Only)")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    finally:
        server.server_close()
