"""Persistent append-only SQLite paper-trading ledger (EUR 0 real capital)."""

from __future__ import annotations

import csv
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import numpy as np

from tradebot_rd import OHLCVBar
from tradebot_rd.data import fetch_symbol_bars
from tradebot_rd.engine import strategy_signal

BACKUP_PATH = Path.home() / "tradebot-backup" / "paper_ledger.db"
# Times the usual daily move. On 2016-2026 prices this blocks no real day of the default funds and two of Bitcoin.
MAX_MOVE = 8.0

_SCHEMA = """
CREATE TABLE IF NOT EXISTS paper_signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    signal_date TEXT NOT NULL,
    symbol TEXT NOT NULL,
    strategy TEXT NOT NULL,
    regime TEXT NOT NULL,
    target_weight REAL NOT NULL,
    ref_close REAL NOT NULL,
    simulated_fill REAL NOT NULL,
    slippage_bps REAL NOT NULL,
    notes TEXT DEFAULT '',
    UNIQUE(signal_date, symbol, strategy)
);
"""


class PaperLedger:
    """SQLite audit log tracking daily forward paper signals without resets."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(_SCHEMA)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def log_signal(
        self,
        signal_date: str,
        symbol: str,
        strategy: str,
        regime: str,
        target_weight: float,
        ref_close: float,
        slippage_bps: float = 10.0,
        notes: str = "",
    ) -> bool:
        """Record a signal once; False if that day was already logged, which is never overwritten."""
        # Pessimistic fill adjusts buy slightly higher for slippage telemetry.
        fill = ref_close * (1.0 + (slippage_bps / 10_000.0)) if target_weight > 0 else ref_close
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT OR IGNORE INTO paper_signals
                (signal_date, symbol, strategy, regime, target_weight, ref_close, simulated_fill, slippage_bps, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (signal_date, symbol.upper(), strategy, regime, target_weight, ref_close, round(fill, 4), slippage_bps, notes),
            )
            return cur.rowcount == 1

    def list_signals(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM paper_signals ORDER BY signal_date DESC, id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    def signals_for(self, symbol: str, strategy: str) -> list[dict[str, Any]]:
        """Every logged day for one symbol and strategy, oldest first."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM paper_signals WHERE symbol = ? AND strategy = ? ORDER BY signal_date",
                (symbol.upper(), strategy),
            ).fetchall()
        return [dict(r) for r in rows]

    def backup(self, path: Path) -> bool:
        """Copy the log to path. False, leaving that copy alone, if it holds days this log has lost."""
        saved = PaperLedger(path)
        keys = [{(r["signal_date"], r["symbol"], r["strategy"]) for r in x.list_signals(-1)} for x in (saved, self)]
        if not keys[0] <= keys[1]:
            return False
        with self._connect() as source, saved._connect() as target:
            source.backup(target)
        return True

    def export_csv(self, out_path: Path) -> Path:
        rows = self.list_signals(limit=100_000)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fields = [
            "signal_date",
            "symbol",
            "strategy",
            "regime",
            "target_weight",
            "ref_close",
            "simulated_fill",
            "slippage_bps",
            "notes",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        return out_path


def check_last_price(bars: list[OHLCVBar]) -> None:
    """Refuse a last price that looks false, because a logged day is never changed."""
    closes = np.array([b.close for b in bars[-62:]], dtype=float)
    moves = closes[1:] / closes[:-1] - 1.0
    if len(moves) > 1 and abs(moves[-1]) > MAX_MOVE * moves[:-1].std():
        raise ValueError(
            f"{bars[-1].date} was not logged. The price moved {moves[-1]:+.1%}, far more than usual, "
            "so it may be an error. The last logged position is held."
        )


def log_today(
    ledger: PaperLedger, cache_dir: Path, symbol: str, strategy: str, slippage_bps: float = 10.0
) -> tuple[bool, dict[str, Any]]:
    """Log the signal from the latest finished session -> (newly logged?, latest logged row)."""
    bars = fetch_symbol_bars(symbol, cache_dir=cache_dir, max_cache_age_hours=1.0)
    check_last_price(bars)
    weights, regimes = strategy_signal(symbol, strategy, bars)
    is_new = ledger.log_signal(
        signal_date=bars[-1].date,
        symbol=symbol,
        strategy=strategy,
        regime=regimes[-1],
        target_weight=round(float(weights[-1]), 2),
        ref_close=bars[-1].close,
        slippage_bps=slippage_bps,
    )
    return is_new, ledger.signals_for(symbol, strategy)[-1]
