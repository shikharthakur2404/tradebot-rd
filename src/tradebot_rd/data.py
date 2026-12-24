"""Public Yahoo Finance v8 JSON market data fetcher with local CSV cache & EU PRIIPs tags."""

from __future__ import annotations

import csv
import datetime as dt
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Optional

from tradebot_rd import OHLCVBar

# Explicit EU/German retail PRIIPs metadata so US ETFs are never assumed tradable on IBKR EU.
EU_ELIGIBILITY: dict[str, str] = {
    "SPY": "US_ETF_BLOCKED_EU_PRIIPS (use SXR8.DE / CSPX.L live)",
    "QQQ": "US_ETF_BLOCKED_EU_PRIIPS (use SXRV.DE live)",
    "GLD": "US_ETF_BLOCKED_EU_PRIIPS (use 4GLD.DE / SGLD.L live)",
    "TLT": "US_ETF_BLOCKED_EU_PRIIPS (use IS04.DE live)",
    "EUNL.DE": "UCITS_EU_ELIGIBLE",
    "SXR8.DE": "UCITS_EU_ELIGIBLE",
    "SXRV.DE": "UCITS_EU_ELIGIBLE",
    "IS04.DE": "UCITS_EU_ELIGIBLE",
    "4GLD.DE": "EU_ETC_CHECK_BROKER",
    "BTC-USD": "CRYPTO_SPOT_SEPARATE_TAX_WALLET",
}

# EUR-quoted Xetra listings: buyable by EU retail, one currency, one closing time.
# SXRV.DE, not EQQQ.DE: Yahoo has had false EQQQ.DE prices (2017-06-05, 2026-12-18).
DEFAULT_UNIVERSE: tuple[str, ...] = ("SXR8.DE", "SXRV.DE", "EUNL.DE", "4GLD.DE", "IS04.DE", "BTC-USD")

_SYMBOL_RE = re.compile(r"[A-Z0-9.^=_-]{1,20}")
_CLOSE_GRACE_S = 30 * 60  # Yahoo quotes run ~15 min late and Xetra has a closing auction


def eu_tag(symbol: str) -> str:
    return EU_ELIGIBILITY.get(symbol.upper(), "CHECK_EU_BROKER_ELIGIBILITY")


def parse_yahoo_chart_json(payload: dict, now: Optional[float] = None) -> list[OHLCVBar]:
    """Parse Yahoo Finance v8 chart JSON into sorted daily rows, leaving out a session still trading."""
    results = payload.get("chart", {}).get("result") or []
    if not results:
        raise ValueError("Yahoo Finance response contained no chart result.")
    node = results[0]
    timestamps = node.get("timestamp") or []
    quote_list = (node.get("indicators") or {}).get("quote") or []
    adj_list = (node.get("indicators") or {}).get("adjclose") or []
    if not timestamps or not quote_list:
        raise ValueError("Yahoo Finance response missing timestamps or OHLC quote arrays.")

    q = quote_list[0]
    opens = q.get("open") or []
    highs = q.get("high") or []
    lows = q.get("low") or []
    closes = q.get("close") or []
    volumes = q.get("volume") or []
    adjcloses = adj_list[0].get("adjclose") if adj_list else closes

    session = ((node.get("meta") or {}).get("currentTradingPeriod") or {}).get("regular") or {}
    now = time.time() if now is None else now
    unfinished_from = session["start"] if session and now < session["end"] + _CLOSE_GRACE_S else float("inf")

    by_date: dict[str, OHLCVBar] = {}
    for i, ts in enumerate(timestamps):
        if i >= len(closes) or closes[i] is None or ts >= unfinished_from:
            continue
        raw_c = float(closes[i])
        if raw_c <= 0.0:
            continue
        adj_c = float(adjcloses[i]) if (i < len(adjcloses) and adjcloses[i] is not None and float(adjcloses[i]) > 0) else raw_c
        ratio = adj_c / raw_c
        o = float(opens[i]) * ratio if (i < len(opens) and opens[i] is not None) else adj_c
        h = float(highs[i]) * ratio if (i < len(highs) and highs[i] is not None) else adj_c
        lo = float(lows[i]) * ratio if (i < len(lows) and lows[i] is not None) else adj_c
        v = float(volumes[i]) if (i < len(volumes) and volumes[i] is not None) else 0.0
        date_str = dt.datetime.fromtimestamp(int(ts), tz=dt.timezone.utc).strftime("%Y-%m-%d")
        by_date[date_str] = OHLCVBar(
            date=date_str,
            open=round(o, 6),
            high=round(max(h, o, adj_c), 6),
            low=round(min(lo, o, adj_c), 6),
            close=round(adj_c, 6),
            volume=round(v, 2),
        )
    bars = [by_date[k] for k in sorted(by_date)]
    # No volume and one price all day means nobody traded. Yahoo's price for such days can be false.
    # Mutual funds never report volume, so they are left as they are.
    if any(b.volume > 0 for b in bars):
        bars = [b for b in bars if b.volume > 0 or b.high > b.low]
    return bars


def save_bars_csv(bars: list[OHLCVBar], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["date", "open", "high", "low", "close", "volume"])
        for b in bars:
            writer.writerow([b.date, b.open, b.high, b.low, b.close, b.volume])


def load_bars_csv(path: Path) -> list[OHLCVBar]:
    bars: list[OHLCVBar] = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            bars.append(
                OHLCVBar(
                    date=row["date"],
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row["volume"]),
                )
            )
    return bars


def fetch_symbol_bars(
    symbol: str,
    cache_dir: Path,
    range_str: str = "10y",
    interval: str = "1d",
    force_refresh: bool = False,
    max_cache_age_hours: float = 12.0,
) -> list[OHLCVBar]:
    """Load daily adjusted bars from local CSV cache or Yahoo Finance v8 public JSON."""
    symbol = symbol.strip().upper()
    if not _SYMBOL_RE.fullmatch(symbol):  # it becomes part of a file path and a URL
        raise ValueError(f"Invalid symbol: {symbol!r}")
    cache_path = cache_dir / f"{symbol}_{range_str}_{interval}.csv"

    if cache_path.is_file() and not force_refresh:
        age_hours = (dt.datetime.now().timestamp() - cache_path.stat().st_mtime) / 3600.0
        if age_hours <= max_cache_age_hours:
            return load_bars_csv(cache_path)

    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}"
        f"?range={range_str}&interval={interval}&includeAdjustedClose=true"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X)"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        bars = parse_yahoo_chart_json(payload)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        if cache_path.is_file():
            print(f"Warning: {symbol} download failed ({exc}); using older saved data.", file=sys.stderr)
            return load_bars_csv(cache_path)
        raise RuntimeError(f"Failed fetching {symbol} from Yahoo Finance: {exc}") from exc

    save_bars_csv(bars, cache_path)
    return bars


def align_bars_by_date(series_map: dict[str, list[OHLCVBar]]) -> tuple[list[str], dict[str, list[OHLCVBar]]]:
    """Inner-join multiple symbol bar lists on shared trading dates."""
    if not series_map:
        return [], {}
    common: Optional[set[str]] = None
    indexed: dict[str, dict[str, OHLCVBar]] = {}
    for sym, bars in series_map.items():
        dmap = {b.date: b for b in bars}
        indexed[sym] = dmap
        keys = set(dmap.keys())
        common = keys if common is None else (common & keys)
    dates = sorted(common or set())
    return dates, {sym: [indexed[sym][d] for d in dates] for sym in series_map}
