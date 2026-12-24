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
- **Also verified 2026-12-24:** Windows 11, Python 3.11.9, numpy 1.26.4, scipy 1.16.1
- **Runtime:** `/usr/bin/python3` (3.9.6) with `numpy`, `scipy`, `sqlite3`, `urllib` (zero pip installs needed)
- **Data Endpoint:** `query1.finance.yahoo.com/v8/finance/chart/<SYMBOL>` verified live returning real daily OHLCV JSON.

## 4. Latest Real-Data Backtest Telemetry (Verified 2026-12-24 · v0.1 + fixes · 10 bps slip + 5 bps fee/side)

| Symbol | Strategy | CAGR % | Max DD % | Sharpe | OOS % | DSR | MC p95 DD | Current Regime (Weight) | Verdict |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| **SXR8.DE** *(S&P 500)* | `buy_and_hold` | 13.63 | -33.78 | 0.87 | +78.67 | 0.810 | -42.49 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **SXR8.DE** *(S&P 500)* | `regime_sma_vol` | 6.53 | -22.14 | 0.64 | +50.19 | 0.569 | -36.55 | `VOL_REDUCED` (0.6x) | `REJECT_STAY_IN_RESEARCH` |
| **SXR8.DE** *(S&P 500)* | `donchian_breakout_atr` | 1.89 | -5.30 | 0.46 | +7.58 | 0.351 | -17.02 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **SXR8.DE** *(S&P 500)* | `sma_crossover` | 7.17 | -33.78 | 0.56 | +50.04 | 0.468 | -46.95 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **SXRV.DE** *(Nasdaq 100)* | `buy_and_hold` | 18.92 | -31.33 | 0.96 | +91.99 | 0.879 | -47.59 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **SXRV.DE** *(Nasdaq 100)* | `regime_sma_vol` | 9.07 | -22.49 | 0.76 | +37.86 | 0.710 | -37.32 | `VOL_REDUCED` (0.4x) | `REJECT_STAY_IN_RESEARCH` |
| **SXRV.DE** *(Nasdaq 100)* | `donchian_breakout_atr` | 0.85 | -8.74 | 0.21 | +8.12 | 0.123 | -23.73 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **SXRV.DE** *(Nasdaq 100)* | `sma_crossover` | 13.42 | -28.38 | 0.80 | +58.00 | 0.747 | -47.68 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **EUNL.DE** *(MSCI World)* | `buy_and_hold` | 11.84 | -33.63 | 0.81 | +72.66 | 0.757 | -42.62 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **EUNL.DE** *(MSCI World)* | `regime_sma_vol` | 3.86 | -24.18 | 0.42 | +40.88 | 0.308 | -40.01 | `VOL_REDUCED` (0.6x) | `REJECT_STAY_IN_RESEARCH` |
| **EUNL.DE** *(MSCI World)* | `donchian_breakout_atr` | 0.62 | -6.79 | 0.18 | +2.78 | 0.099 | -20.72 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **EUNL.DE** *(MSCI World)* | `sma_crossover` | 4.56 | -33.63 | 0.41 | +46.23 | 0.288 | -49.49 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **4GLD.DE** *(Gold)* | `buy_and_hold` | 11.87 | -30.28 | 0.82 | +92.55 | 0.769 | -39.87 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **4GLD.DE** *(Gold)* | `regime_sma_vol` | 8.33 | -20.58 | 0.83 | +87.75 | 0.783 | -29.10 | `CASH_DEFENSE` (0.0x) | `REJECT_STAY_IN_RESEARCH` |
| **4GLD.DE** *(Gold)* | `donchian_breakout_atr` | 3.66 | -10.00 | 0.75 | +19.70 | 0.692 | -16.49 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **4GLD.DE** *(Gold)* | `sma_crossover` | 10.29 | -22.17 | 0.81 | +92.90 | 0.763 | -35.74 | `CASH_DEFENSE` (0.0x) | `REJECT_STAY_IN_RESEARCH` |
| **IS04.DE** *(20y US bonds)* | `buy_and_hold` | -1.15 | -47.19 | -0.01 | -6.54 | 0.030 | -64.95 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **IS04.DE** *(20y US bonds)* | `regime_sma_vol` | -1.09 | -37.76 | -0.09 | -22.87 | 0.016 | -47.66 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **IS04.DE** *(20y US bonds)* | `donchian_breakout_atr` | 0.54 | -11.67 | 0.16 | -6.00 | 0.090 | -18.99 | `BREAKOUT_LONG` (0.6x) | `REJECT_STAY_IN_RESEARCH` |
| **IS04.DE** *(20y US bonds)* | `sma_crossover` | 2.07 | -22.93 | 0.26 | -14.29 | 0.152 | -38.13 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **BTC-USD** *(Bitcoin)* | `buy_and_hold` | 48.48 | -83.40 | 0.93 | +53.11 | 0.858 | -93.47 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **BTC-USD** *(Bitcoin)* | `regime_sma_vol` | 9.16 | -19.28 | 0.83 | +19.63 | 0.782 | -33.01 | `CASH_DEFENSE` (0.0x) | `REJECT_STAY_IN_RESEARCH` |
| **BTC-USD** *(Bitcoin)* | `donchian_breakout_atr` | 8.90 | -9.04 | 1.22 | +23.93 | 0.982 | -17.15 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **BTC-USD** *(Bitcoin)* | `sma_crossover` | 28.98 | -69.34 | 0.75 | -18.93 | 0.693 | -90.34 | `CASH_DEFENSE` (0.0x) | `REJECT_STAY_IN_RESEARCH` |
| **Dual Momentum** *(SXR8/SXRV/EUNL/4GLD, from 2017-06)* | `dual_momentum_rotation` | 12.46 | -28.38 | 0.74 | — | 0.671 | — | Active: `EUNL.DE` (1.0x) | Trails SXR8.DE buy & hold (14.25 CAGR, 0.89 Sharpe) |

> **Key Honest Finding:** On the stock-index ETFs, gold and Bitcoin, **no strategy earned more than simply holding**. They lowered the worst drop, mostly by being in cash. `BTC-USD donchian_breakout_atr` is the only pair above DSR 0.95 (Sharpe `1.22`, MaxDD `-9.04%`), but it grew 1.00 to about 2.3 while holding grew it to about 52. No pair has passed the 90-day forward gate.
>
> Numbers from before 2026-12-24 are not comparable: DSR used a smaller trial count, Monte Carlo ran 2,000 paths, and the symbols were US-listed.

## 5. Session Log
- **2026-12-19:** Completed [`TRADEBOT_DEEP_RESEARCH.md`](TRADEBOT_DEEP_RESEARCH.md) (22 Reddit threads + MDN/Medium/HN/TRM Labs scam audit).
- **2026-12-21 (Buildout):** Scaffolded full `tradebot-rd` v0.1 quant engine (`data.py`, `strategies.py`, `engine.py`, `stats.py`, `ledger.py`, `dashboard.py`, `cli.py`, macOS launcher, 5/5 unit tests passing). Fetched real 10-year Yahoo Finance data (`SPY`, `QQQ`, `GLD`, `TLT`, `EUNL.DE`, `BTC-USD`), generated JSON reports, and logged Day 1 forward paper signals (`EUNL.DE` `VOL_REDUCED 0.6x`, `SPY` `CASH_DEFENSE 0.0x`).
- **2026-12-24 (Fixes + Windows):** Default symbols are now EUR Xetra listings (`EQQQ.DE` rejected: false Yahoo prices on 2017-06-05 and 2026-12-18; `SXRV.DE` used). Unfinished trading days are left out. The paper ledger is append-only and its forward result vs buy & hold now feeds gate 5. DSR always counts 18 trials. Sortino uses true downside deviation. Monte Carlo runs 5,000 paths. Checked that filling at the next open instead of the same close changes CAGR by less than 0.7 points, so the fill rule stayed. Added `Launch Tradebot Lab.bat`; `paper-step` logs every pair. 11/11 tests passing.
- **2026-12-24 (Daily log automated):** Windows scheduled task `Tradebot paper log` runs `paper-step` at 19:00 daily on the Windows PC (after the Xetra close; a missed run starts when the PC is next on). Forward day 1 = 2026-12-23, 18 pairs logged.
- **2026-12-24 (Dashboard redesign + repo survey):** Checked public repos before adding anything. Took report ideas (no code) from QuantStats and pyfolio-reloaded (Apache-2.0). Not used: backtesting.py (AGPL-3.0), Freqtrade (GPL-3.0, live trading), VectorBT (Commons Clause), Nautilus Trader and Qlib (far larger than needed), Lightweight Charts (200 KB plus a required TradingView link, and the built-in SVG chart covers the need). The page now lives in `src/tradebot_rd/dashboard.html`. Design rule: amber is only ever the rule, slate is only ever holding. Reports now carry every day (no downsampling), monthly returns and the invested share. 13/13 tests passing.
- **2026-12-24 (Beginner help):** Readers may be new to trading, so the dashboard has a "New here?" guide and a `?` on every term. New terms on the page need one too: add `data-help` in the HTML or call `help(text)`.
