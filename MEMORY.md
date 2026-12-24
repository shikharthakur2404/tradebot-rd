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
| **SXR8.DE** *(S&P 500)* | `buy_and_hold` | 14.72 | -33.78 | 0.91 | +75.38 | 0.811 | -42.39 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **SXR8.DE** *(S&P 500)* | `regime_sma_vol` | 7.05 | -22.14 | 0.66 | +47.42 | 0.562 | -36.19 | `VOL_REDUCED` (0.6x) | `REJECT_STAY_IN_RESEARCH` |
| **SXR8.DE** *(S&P 500)* | `donchian_breakout_atr` | 1.97 | -5.30 | 0.46 | +10.37 | 0.331 | -17.06 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **SXR8.DE** *(S&P 500)* | `sma_crossover` | 7.81 | -33.78 | 0.58 | +47.28 | 0.467 | -46.23 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **SXRV.DE** *(Nasdaq 100)* | `buy_and_hold` | 19.50 | -31.33 | 0.96 | +88.16 | 0.854 | -48.23 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **SXRV.DE** *(Nasdaq 100)* | `regime_sma_vol` | 9.85 | -22.49 | 0.79 | +35.74 | 0.706 | -36.20 | `VOL_REDUCED` (0.4x) | `REJECT_STAY_IN_RESEARCH` |
| **SXRV.DE** *(Nasdaq 100)* | `donchian_breakout_atr` | 1.36 | -6.92 | 0.32 | +9.70 | 0.196 | -21.10 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **SXRV.DE** *(Nasdaq 100)* | `sma_crossover` | 14.65 | -28.38 | 0.83 | +54.85 | 0.745 | -47.23 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **EUNL.DE** *(MSCI World)* | `buy_and_hold` | 12.51 | -33.63 | 0.83 | +70.88 | 0.742 | -43.17 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **EUNL.DE** *(MSCI World)* | `regime_sma_vol` | 4.17 | -24.18 | 0.44 | +39.42 | 0.305 | -39.57 | `VOL_REDUCED` (0.6x) | `REJECT_STAY_IN_RESEARCH` |
| **EUNL.DE** *(MSCI World)* | `donchian_breakout_atr` | 0.63 | -6.79 | 0.17 | +5.76 | 0.094 | -20.44 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **EUNL.DE** *(MSCI World)* | `sma_crossover` | 5.06 | -33.63 | 0.43 | +44.72 | 0.295 | -49.74 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **4GLD.DE** *(Gold)* | `buy_and_hold` | 12.96 | -30.28 | 0.86 | +86.88 | 0.778 | -38.85 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **4GLD.DE** *(Gold)* | `regime_sma_vol` | 9.16 | -20.58 | 0.88 | +91.34 | 0.789 | -28.91 | `CASH_DEFENSE` (0.0x) | `REJECT_STAY_IN_RESEARCH` |
| **4GLD.DE** *(Gold)* | `donchian_breakout_atr` | 4.15 | -10.01 | 0.82 | +20.05 | 0.733 | -15.83 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **4GLD.DE** *(Gold)* | `sma_crossover` | 11.24 | -22.17 | 0.85 | +93.97 | 0.763 | -36.14 | `CASH_DEFENSE` (0.0x) | `REJECT_STAY_IN_RESEARCH` |
| **IS04.DE** *(20y US bonds)* | `buy_and_hold` | -1.13 | -47.19 | -0.00 | +3.97 | 0.032 | -63.81 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **IS04.DE** *(20y US bonds)* | `regime_sma_vol` | -0.68 | -35.67 | -0.04 | -20.28 | 0.025 | -46.28 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **IS04.DE** *(20y US bonds)* | `donchian_breakout_atr` | 0.47 | -11.67 | 0.14 | -6.00 | 0.076 | -18.96 | `BREAKOUT_LONG` (0.6x) | `REJECT_STAY_IN_RESEARCH` |
| **IS04.DE** *(20y US bonds)* | `sma_crossover` | 2.42 | -21.94 | 0.29 | -13.19 | 0.162 | -38.55 | `RISK_ON` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **BTC-USD** *(Bitcoin)* | `buy_and_hold` | 37.31 | -83.40 | 0.81 | +82.16 | 0.738 | -94.34 | `ALWAYS_LONG` (1.0x) | `REJECT_STAY_IN_RESEARCH` |
| **BTC-USD** *(Bitcoin)* | `regime_sma_vol` | 9.71 | -19.28 | 0.85 | +31.98 | 0.782 | -33.67 | `CASH_DEFENSE` (0.0x) | `REJECT_STAY_IN_RESEARCH` |
| **BTC-USD** *(Bitcoin)* | `donchian_breakout_atr` | 8.12 | -9.04 | 1.15 | +25.17 | 0.962 | -16.65 | `CASH_FLAT` (0.0x) | `PAPER_FORWARD_TEST_CANDIDATE` |
| **BTC-USD** *(Bitcoin)* | `sma_crossover` | 30.89 | -69.34 | 0.77 | -3.55 | 0.693 | -90.51 | `CASH_DEFENSE` (0.0x) | `REJECT_STAY_IN_RESEARCH` |
| **Dual Momentum** *(SXR8/SXRV/EUNL/4GLD, from 2017-06)* | `dual_momentum_rotation` | 10.54 | -28.38 | 0.65 | — | 0.557 | — | Active: `EUNL.DE` (1.0x) | Trails SXR8.DE buy & hold (14.28 CAGR, 0.89 Sharpe). Was 12.46 before a few no-trade days were left out, so it depends on the exact rotation day |

> **Key Honest Finding:** On the stock funds, gold and Bitcoin, **no strategy earned more than simply holding**. On the three stock funds no rule was ahead over any 5-year stretch, and none of the nearby settings beat holding. The rules did lower the worst drop, mostly by being in cash. On US bonds, which lost money, all three rules did better than holding. `BTC-USD donchian_breakout_atr` is the only pair above DSR 0.95, but it grew 1.00 to 2.09 while holding grew it to 20.10. No pair has passed the 90-day forward gate.
>
> Results start after the first 200 trading days. Earlier numbers are not comparable: holding had a head start of about 9 months while the rules waited for their averages.

## 5. Session Log
- **2026-12-19:** Completed [`TRADEBOT_DEEP_RESEARCH.md`](TRADEBOT_DEEP_RESEARCH.md) (22 Reddit threads + MDN/Medium/HN/TRM Labs scam audit).
- **2026-12-21 (Buildout):** Scaffolded full `tradebot-rd` v0.1 quant engine (`data.py`, `strategies.py`, `engine.py`, `stats.py`, `ledger.py`, `dashboard.py`, `cli.py`, macOS launcher, 5/5 unit tests passing). Fetched real 10-year Yahoo Finance data (`SPY`, `QQQ`, `GLD`, `TLT`, `EUNL.DE`, `BTC-USD`), generated JSON reports, and logged Day 1 forward paper signals (`EUNL.DE` `VOL_REDUCED 0.6x`, `SPY` `CASH_DEFENSE 0.0x`).
- **2026-12-24 (Fixes + Windows):** Default symbols are now EUR Xetra listings (`EQQQ.DE` rejected: false Yahoo prices on 2017-06-05 and 2026-12-18; `SXRV.DE` used). Unfinished trading days are left out. The paper ledger is append-only and its forward result vs buy & hold now feeds gate 5. DSR always counts 18 trials. Sortino uses true downside deviation. Monte Carlo runs 5,000 paths. Checked that filling at the next open instead of the same close changes CAGR by less than 0.7 points, so the fill rule stayed. Added `Launch Tradebot Lab.bat`; `paper-step` logs every pair. 11/11 tests passing.
- **2026-12-24 (Daily log automated):** Windows scheduled task `Tradebot paper log` runs `paper-step` at 19:00 daily on the Windows PC (after the Xetra close; a missed run starts when the PC is next on). Forward day 1 = 2026-12-23, 18 pairs logged.
- **2026-12-24 (Dashboard redesign + repo survey):** Checked public repos before adding anything. Took report ideas (no code) from QuantStats and pyfolio-reloaded (Apache-2.0). Not used: backtesting.py (AGPL-3.0), Freqtrade (GPL-3.0, live trading), VectorBT (Commons Clause), Nautilus Trader and Qlib (far larger than needed), Lightweight Charts (200 KB plus a required TradingView link, and the built-in SVG chart covers the need). The page now lives in `src/tradebot_rd/dashboard.html`. Design rule: amber is only ever the rule, slate is only ever holding. Reports now carry every day (no downsampling), monthly returns and the invested share. 13/13 tests passing.
- **2026-12-24 (Beginner help):** Readers may be new to trading, so the dashboard has a "New here?" guide and a `?` on every term. New terms on the page need one too: add `data-help` in the HTML or call `help(text)`.
- **2026-12-24 (Beginner tools + fair start):** Research first (sources in `TRADEBOT_DEEP_RESEARCH.md`, section 7). Fixed an unfair comparison: results now start at `FIRST_BAR`, when every rule can act. Added the start-date test, the nearby-settings test, the euro view, the practice round and a warning when the paper log stops. Left out on purpose: German tax estimates (sources were incomplete for gold, Bitcoin and loss offsetting) and interest on cash (a search summary put the effect at about 1 point; the source itself could not be opened). 16/16 tests passing.
- **2026-12-24 (Automatic tests):** `.github/workflows/tests.yml` runs the tests on macOS (with `/usr/bin/python3`, like the launcher) and Windows for every pull request. Added a test that starts the dashboard. 17/17 passing on Windows; the first macOS run happens when the pull request is opened.
- **2026-12-24 (Log protection + security):** `paper-step` copies the log to `~/tradebot-backup/paper_ledger.db` and never overwrites a copy that holds days the log has lost. Days without any trade (no volume, one price) are left out in `parse_yahoo_chart_json`; both known false `EQQQ.DE` prices were such days. `check_last_price` also refuses to log a move above 8 times the usual one. Dashboard: refuses unknown host names (DNS rebinding could read and write the log before), limits request size and slippage, sends a Content-Security-Policy, and no longer shares its port on Windows. 20/20 tests passing.
- **2026-12-25 (Penny):** Added a rule-based helper to `dashboard.html`: briefing, changes since the last visit (kept in the browser), reasons for a position, word explanations taken from the `?` texts, typo tolerance, and speech with installed voices only, because online voices would send the text away. She refuses buy or sell advice. `/api/overview` now returns the log and backup status, and the page warns when the backup holds more than the log. macOS and Windows tests passed on GitHub for the first time. 21/21 tests passing. The voice was checked in Edge; the app's Browser pane does not play speech.
