# Tradebot R&D — Persistent Session Memory

> **Rule for all AI agents:** Read this file before touching `tradebot-rd`. Update **Backtest Telemetry** and **Session Log** after every session. **Never** bypass paper-only guardrails or promise guaranteed returns.

## 1. Mission & Legal Guardrails
- **Status:** Secondary **€0 Paper-Trading & Quant R&D Lab** (never live capital until all 5 promotion gates pass!).
- **Core Philosophy:** Replace hype-driven "11 LLM bots" with deterministic, friction-aware math (**0 API tokens**). Solve crash protection via **200-SMA + EWMA volatility regime targeting** and **dual-momentum rotation**, not reckless leveraged shorting.
- **German / EU Hard Rules:**
  - **BaFin:** Trading *only* your own capital privately is allowed. Pooling money, managing third-party funds, or selling automated *"buy/sell now"* signals requires BaFin licensing (WpIG / KWG / MiFID II).
  - **PRIIPs (`Error 10091`):** Retail EU accounts on IBKR cannot buy US-domiciled ETFs/options (`SPY`, `QQQ`, `GLD`, `TLT`). Use **UCITS EU equivalents** (`EUNL.DE`, `SXR8.DE`, `4GLD.DE`, etc.) for any future EU broker execution.
  - **Crypto FIFO (§ 23 EStG):** Never run automated bots on the same wallet holding long-term (>1 yr) tax-free coins.

## 2. 5 Hard Promotion Gates (Paper → Micro-Live Decision)
1. **OOS Walk-Forward:** Positive net return after **10 bps slippage + 5 bps fee/side** across ≥ 2 regimes (incl. 2022 bear market).
2. **Deflated Sharpe Ratio (DSR) > 0.95** (adjusted for number of trials, skewness, kurtosis).
3. **Monte Carlo 95th-pct Max Drawdown < 25%** (5,000 bootstrapped paths).
4. **90+ Days Live Forward Paper ("No Reset"):** Beats buy-and-hold benchmark on risk-adjusted Sharpe/Calmar.
5. **Strict Legal Separation:** Own personal capital, own broker account, separate tax wallet, clean SQLite CSV audit log.

## 3. Environment Telemetry (Verified 2026-12-21)
- **Hardware:** Mac **Apple M1 · 8 GB RAM** (`arm64`)
- **Runtime:** `/usr/bin/python3` (3.9.6) with `numpy`, `scipy`, `sqlite3`, `urllib` (zero pip installs needed)
- **Data Endpoint:** `query1.finance.yahoo.com/v8/finance/chart/<SYMBOL>` verified live returning real daily OHLCV JSON.

## 4. Latest Real-Data Backtest Telemetry (Verified 2026-12-21 · 10 bps slip + 5 bps fee/side)

| Symbol (EU Tag) | Strategy | CAGR % | Max DD % | Sharpe | OOS % | DSR | MC p95 DD | Current Regime (Weight) | Verdict |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| **SPY** *(2,514 bars, 2016–2026)* | `buy_and_hold` | 14.20 | -33.72 | 0.82 | +72.80 | 0.819 | -44.69 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **SPY** | `regime_sma_vol` | 7.37 | **-19.63** | 0.73 | +42.38 | 0.734 | -32.28 | `CASH_DEFENSE` (0.0x) | `REJECT_STAY_IN_RESEARCH` |
| **SPY** | `donchian_breakout_atr` | 1.55 | **-11.43** | 0.42 | +9.23 | 0.366 | **-17.47** | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **EUNL.DE** *(UCITS, 2,540 bars)* | `buy_and_hold` | 11.50 | -33.63 | 0.79 | +66.37 | 0.795 | -42.97 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **EUNL.DE** *(UCITS)* | `regime_sma_vol` | 3.81 | -24.18 | 0.42 | +37.25 | 0.372 | -39.16 | `VOL_REDUCED` (0.6x) | `REJECT_STAY_IN_RESEARCH` |
| **EUNL.DE** *(UCITS)* | `donchian_breakout_atr` | 0.62 | **-6.79** | 0.18 | +2.08 | 0.136 | **-20.41** | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **BTC-USD** *(3,652 bars, 2016–2026)* | `buy_and_hold` | 49.20 | -83.40 | 0.93 | +61.58 | 0.900 | -93.14 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **BTC-USD** | **`donchian_breakout_atr`** | **8.90** | **-9.04** | **1.22** | **+24.44** | **0.989** | **-17.40** | `CASH_FLAT` (0.0x) | **`PAPER_FORWARD_TEST_CANDIDATE`** |
| **Dual Momentum** *(SPY/QQQ/EUNL.DE/GLD)* | `dual_momentum_rotation` | 10.88 | -29.93 | 0.62 | — | 0.812 | — | Active: `EUNL.DE` (1.0x) | Research Benchmark |

> **Key Honest Finding:** Notice how **zero** strategies yet pass the 90-day forward paper gate (`1/90` logged today in `data/paper_ledger.db`). However, **`BTC-USD donchian_breakout_atr` (`55/20 + ATR stop`)** achieved **Sharpe `1.22`**, **DSR `0.989` (>0.95)**, and slashed BTC's **-83.4% crash down to -9.04% MaxDD** — proving that deterministic crash-defense math beats LLM hype.

## 5. Session Log
- **2026-12-19:** Completed [`TRADEBOT_DEEP_RESEARCH.md`](TRADEBOT_DEEP_RESEARCH.md) (22 Reddit threads + MDN/Medium/HN/TRM Labs scam audit).
- **2026-12-21 (Buildout):** Scaffolded full `tradebot-rd` v0.1 quant engine (`data.py`, `strategies.py`, `engine.py`, `stats.py`, `ledger.py`, `dashboard.py`, `cli.py`, macOS launcher, 5/5 unit tests passing). Fetched real 10-year Yahoo Finance data (`SPY`, `QQQ`, `GLD`, `TLT`, `EUNL.DE`, `BTC-USD`), generated JSON reports, and logged Day 1 forward paper signals (`EUNL.DE` `VOL_REDUCED 0.6x`, `SPY` `CASH_DEFENSE 0.0x`).
