"""Persistent SQLite double-entry paper-trading ledger (EUR 0 real capital)."""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import Any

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

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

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
    ) -> None:
        # Pessimistic fill adjusts buy slightly higher for slippage telemetry.
        fill = ref_close * (1.0 + (slippage_bps / 10_000.0)) if target_weight > 0 else ref_close
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO paper_signals
                (signal_date, symbol, strategy, regime, target_weight, ref_close, simulated_fill, slippage_bps, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (signal_date, symbol.upper(), strategy, regime, target_weight, ref_close, round(fill, 4), slippage_bps, notes),
            )

    def list_signals(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM paper_signals ORDER BY signal_date DESC, id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    def unique_forward_days(self, symbol: str | None = None, strategy: str | None = None) -> int:
        query = "SELECT COUNT(DISTINCT signal_date) FROM paper_signals WHERE 1=1"
        params: list[Any] = []
        if symbol:
            query += " AND symbol = ?"
            params.append(symbol.upper())
        if strategy:
            query += " AND strategy = ?"
            params.append(strategy)
        with self._connect() as conn:
            row = conn.execute(query, params).fetchone()
        return int(row[0]) if row else 0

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
