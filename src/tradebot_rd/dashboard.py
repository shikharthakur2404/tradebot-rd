"""Zero-dependency local dashboard for tradebot-rd (http://127.0.0.1:8788)."""

from __future__ import annotations

import json
import os
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import numpy as np

from tradebot_rd.data import DEFAULT_UNIVERSE, fetch_symbol_bars
from tradebot_rd.engine import SETTINGS, compare_settings, run_strategy, start_date_test, summarize_symbol
from tradebot_rd.ledger import BACKUP_PATH, PaperLedger, log_today

_PAGE = Path(__file__).with_name("dashboard.html")
_MAX_BODY = 10_000
# The page may talk only to this server, and no other page may embed it.
_CSP = (
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; "
    "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)


class _Server(ThreadingHTTPServer):
    # On Windows, address reuse lets a second program silently share the port.
    allow_reuse_address = os.name != "nt"


def _overview(cache_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for symbol in DEFAULT_UNIVERSE:
        try:
            rows.append(summarize_symbol(symbol, fetch_symbol_bars(symbol, cache_dir=cache_dir)))
        except (RuntimeError, ValueError) as exc:  # one bad download must not hide the others
            rows.append({"symbol": symbol, "error": str(exc)})
    return rows


def _log_status(ledger: PaperLedger, backup: Path) -> dict[str, Any]:
    rows = ledger.list_signals(-1)
    saved = PaperLedger(backup).list_signals(-1) if backup.is_file() else []
    return {
        "last": rows[0]["signal_date"] if rows else None,
        "days": len({r["signal_date"] for r in rows}),
        "rows": len(rows),
        "backup_rows": len(saved),
    }


def start_dashboard(root: Path, port: int = 8788, open_browser: bool = True) -> None:
    cache_dir = root / "data" / "cache"
    ledger = PaperLedger(root / "data" / "paper_ledger.db")

    class Handler(BaseHTTPRequestHandler):
        timeout = 30  # drop stalled connections

        def _is_foreign(self) -> bool:
            """Refuse unknown host names, or a website could reach the lab through DNS rebinding."""
            if self.headers.get("Host", "").rsplit(":", 1)[0] in {"127.0.0.1", "localhost"}:
                return False
            self._send_json(403, {"error": "Open the lab at 127.0.0.1 or localhost."})
            return True

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            self._send(code, "application/json", json.dumps(payload, ensure_ascii=False).encode("utf-8"))

        def _send(self, code: int, mime: str, raw: bytes) -> None:
            self.send_response(code)
            self.send_header("Content-Type", f"{mime}; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Content-Security-Policy", _CSP)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:  # noqa: N802
            if self._is_foreign():
                return
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path in {"/", "/index.html"}:
                self._send(200, "text/html", _PAGE.read_bytes())
                return
            qs = urllib.parse.parse_qs(parsed.query)
            sym = qs.get("symbol", ["EUNL.DE"])[0]
            strat = qs.get("strategy", ["regime_sma_vol"])[0]
            try:
                if parsed.path == "/api/overview":
                    self._send_json(200, {"rows": _overview(cache_dir), "log": _log_status(ledger, BACKUP_PATH)})
                elif parsed.path == "/api/backtest":
                    slip = float(qs.get("slippage", ["10"])[0])
                    if not 0.0 <= slip <= 1000.0:  # also refuses nan
                        raise ValueError("Slippage must be between 0% and 10%.")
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
            if self._is_foreign():
                return
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/api/paper-step":
                # Requiring JSON makes browsers block other websites from posting here.
                if self.headers.get("Content-Type") != "application/json":
                    self._send_json(415, {"error": "Expected application/json"})
                    return
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    if not 0 <= length <= _MAX_BODY:
                        raise ValueError("Request too large.")
                    body = json.loads(self.rfile.read(length))
                    is_new, row = log_today(ledger, cache_dir, str(body["symbol"]), str(body["strategy"]))
                    self._send_json(200, {"is_new": is_new, "row": row})
                except Exception as exc:
                    self._send_json(500, {"error": str(exc)})
                return
            self._send_json(404, {"error": "Not found"})

    url = f"http://127.0.0.1:{port}"
    try:
        server = _Server(("127.0.0.1", port), Handler)
    except OSError as exc:
        raise RuntimeError(f"Port {port} is in use. If the lab is already running, open {url}") from exc
    print(f"Tradebot R&D Lab running at {url} (Paper Trading Only)")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    finally:
        server.server_close()
