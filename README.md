# tradebot-rd

Zero-API-cost, pure-Python quantitative research, crash-defense regime testing, statistical anti-overfitting lab, and pessimistic paper-trading simulator.

> **HARD GUARDRAIL:** Paper-trading & research **ONLY**. No live broker order routing, no pooled funds, no sold signals (Germany/EU BaFin & PRIIPs compliant).

## Stack (€0)
- Already installed `/usr/bin/python3` + `numpy` + `scipy` + `sqlite3` + `urllib` (zero pip installs needed).
- Real public OHLCV daily data via Yahoo Finance v8 JSON endpoint cached locally in `data/cache/`.

## Quick Commands
```zsh
# Fetch real 10-year daily history (SPY, QQQ, GLD, TLT, EUNL.DE, BTC-USD)
PYTHONPATH=src /usr/bin/python3 -m tradebot_rd.cli fetch --range 10y

# Run friction-aware backtests + Walk-Forward + Deflated Sharpe + Monte Carlo (5,000 paths)
PYTHONPATH=src /usr/bin/python3 -m tradebot_rd.cli backtest --symbol SPY

# Run daily crash-defense dual-momentum rotation across EUNL.DE/GLD/TLT (EU-eligible proxies)
PYTHONPATH=src /usr/bin/python3 -m tradebot_rd.cli rotate

# Record today's forward paper signal into persistent SQLite ledger
PYTHONPATH=src /usr/bin/python3 -m tradebot_rd.cli paper-step --symbol SPY

# Launch interactive local Web Dashboard (http://127.0.0.1:8788)
PYTHONPATH=src /usr/bin/python3 -m tradebot_rd.cli dashboard
```
Or double-click **`Launch Tradebot Lab.command`** on macOS.
