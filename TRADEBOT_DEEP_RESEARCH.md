# Tradebot R&D — Deep Research, Source Audit & Maximum Self-Built Quant Optimization Blueprint

> **Date:** 2026-12-19  
> **Hardware Baseline (Verified):** Mac **Apple M1 · 8 GB Unified Memory** · `arm64` · Python 3.11  
> **Strategic Status:** **Secondary R&D Sandbox (Paper Trading Only — €0 Capital Risked)** until Option 2 (Clipping) proves consistent weekly execution & real revenue  
> **Core Question Answered:** *Can we build our own 100% custom Python trading system for €0 external API/SaaS cost, without falling for Instagram Reel hype — and where is the hard wall between what Python controls vs. what the market/law controls?*

---

## 1. What We Have Already Done (Baseline State)

| Workstream | Artifact / Location | Key Finding / Status |
| :--- | :--- | :--- |
| Viral pitch teardown ("11 AI bots with cloud") | Conversation analysis + PDFs | Decoded `"cloud"` → **Claude**; traced directly to open-source **`Jakeschincariol/day-trader-skill`** (11 Claude Code skills, defaults to paper trading + human `"yes"` gate) |
| Alternative open-source repo audit | `TauricResearch/TradingAgents`, `virattt/ai-hedge-fund`, `zubair-trabzada/ai-trading-claude` | Verified multi-agent token burn (**50k–200k+ tokens/run ≈ $0.15–$0.75+ frontier API**) makes naive 24/7 polling lose money fast ($100–$400+/mo before trading) |
| Bilingual partner deliverables | `~/Documents/partner_proposal_{en,de}.pdf` | Visually verified 5-page A4 PDFs (EN + DE) with diagrams, tables, GitHub links, BaFin summary |
| Hybrid R&D architecture | Defined in partner proposal | **Deterministic Python does 9/11 jobs (0 tokens)** → top 3–5 setups only → optional 1 local LLM filter (`Ollama`) → **Alpaca Paper Sandbox (€0)** → **60-day audit vs. S&P 500 / MSCI World** |
| Live trading code status | `Projects/tradebot-rd/` (research only) | **Intentionally unbuilt** until Option 2 Day-7/14 gates pass (protects time & capital from unvalidated hype) |

---

## 2. Source Audit (22 Verified Reddit Threads + Market/Repo References)

> **Transparency Note on Instagram Reels:** Instagram blocks search-engine indexing of individual `/reel/` permalinks and video transcripts (login/anti-crawl wall). Zero fabricated or guessed Reel URLs are listed below. This audit documents **22 distinct, real Reddit threads** across `r/algotrading`, `r/ClaudeAI`, `r/ai_trading`, `r/LocalLLaMA`, `r/Python`, and `r/Finanzen` **plus 5 verified repo/ecosystem references** analyzing the exact Instagram-marketed "Claude trading bot" funnels. If you share specific Reel clips/screenshots, they can be dissected line-by-line.

### A. Verified Reddit Threads (22 Distinct Sources)

#### Cluster 1: AI / LLM / Claude Trading Bots — Live & 1-Year Forward Tests
1. **r/algotrading — 1-Year "No Reset" AI Trading Arena (16 LLMs, ~19,985 Trades, $10k Paper Each)** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFD3Fex3hsYJx1dk8glaoIEXgw3U8f36E9SpeIjgSybEA9ZIZsZpXvf4bnvOrhBuDTnXhtaxWXP0Irg5WCGmmmW0lV7OyQnDe8V5P7wHsYfeKb50FsdVoRii7DA4dYb9Fz9syripBCZQtkgaa5FPJJtN585lCJadKIvyvSa_hBltLlPM4WouHIkhSAezI7OsifFV0Cpk0et9tHGe3ABwA==))
   - *Data:* 5 markets (BTC, S&P 500, NVDA, EUR/USD, Gold), 4h interval, fees + slippage included. Leaders: Gemini 3.1 Pro +81.6% (-22.2% DD, 41.7% WR), Kimi K2.5 +39.5% (-16.6% DD), GPT-5.4 +21.0% (-22.6% DD). Losers bled **-41% to -48% DD** (price-only variants).
2. **r/algotrading — Community Breakdown: Doing Less & Holding Cash Beat Hyper-Active LLMs** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHGN-9Mb798GmWFHxUTpJ9uMycBLCWdd_WPIWklgLaZnWDI9oqrcQZ893Fvw5UBLb8ZS-I5PpN_H76KMlDBQZ_DR6PmW_N3uigAlv4HXVG6_BMSsY9bIj8DIZ2GyNMZif6CNkgJG8z9Ljdwv3HrW8bwG5HiG7jQw163ECBDH3n4Z4xYJiUwp_Xjh9i4IiBVbse8fIfx1_aVwQbqVdxk))
   - *Takeaway:* Hyper-active models bled -9% to -11%+ in fees/churn. **Forward paper tests without resets** are mandatory because LLM backtests suffer severe **training-data leakage** (LLMs already memorized past crashes/rallies!).
3. **r/algotrading — Claude Opus/Sonnet Paper Trading Bot Progress Logs** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFf535_HmTJOmVB2t6-hPWBGpkty3bDh8l26LGB6fcTtHznusimS188mvBab0gJRVjbjrawmlhRcK0UfknYY2MUjvLZ_dMqJFLajgp0MAyZlwWwyi4JX2m9kCxzZAp4Jfts6FXV2795Y55SVI9LSqF1XxGrqpqxL4K1Chcxae4wt3MYJDdj3fVy0B-67S8-QKdZJ3AyxypijqG1L6U=))
   - *Takeaway:* Mixed results; weekly green streaks alternate with choppy-market long drawdowns.
4. **r/algotrading — Consensus: "AI Won't Invent an Edge If You Don't Have One"** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHjK8VSEqZVdDoPI_7l7vql2MMFOZpxESEBmxPtxg6UpN7t9tKwZzIt4vKn10Huzx8AGjFOlqqxozUmUBTM9WIikRREqWbseETgPeXNs1WpyRzSV3TvL4dPIvcsNtM_pVZ9MP-WdX0kqMA3yX7WdvWF_CRwu-VY7o_ZLGxxFynCfKGY7R6FrZCh9WEm0fT7dArHYgRoxbQRCoaVcdE))
   - *Takeaway:* LLMs excel at writing/refactoring deterministic code and automating risk rules — not inventing magic alpha from raw prompts.
5. **r/ClaudeAI / r/ai_trading — Using Claude as Weekly "Manager" Over Deterministic Bots** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE4n-KE7SstEYfLEn4NFwlIqtKsjlqbdOuM6TDSn0_Oxh9QMzFyyZYbEGl4iq_MlLxKPRgoBgtMhJdlJP9HjiOt2l_lmrghBVWNNfO6PKkWOV7FS_HZajF3tC2IeIJKMZ0RBgJM9Up7YBTxlOqelhwTb63TVkux7G4azrCk_nK9PuCfUeMEcns2WoCobXM-Ggu8WlxRw4N8KegLDl8=))
   - *Key Optimization:* Schedule LLM review **once daily/weekly** over logs & metrics instead of calling it on every candle.
6. **r/AI_Agents / r/ClaudeAI — `TradingAgents` Multi-Agent Setup Overhead** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHkQCFM2sz_nB75Ly6UWlPSrSOd07uV7at9Mu_ZjFCPBFVcQxAZczddTVwAO6Xkxy2etWCGbKK6B46WCyzs7qFinmultZsl67X-a-9f95t62ANsy86VAR42FxfjQciQqYAnKqAtOJgQOVlue_5z9t8y9OzFLUq-O7ZKXtEeSz8x_qeXP_8sk3kAeRGim0Dx8UiSDK310eD9xA==))
   - *Takeaway:* Heavy dependency/Docker overhead and high API costs unless stripped down to lightweight local Python.
7. **r/ClaudeAI — Free API Aggregator Workflow (`yfinance` + SEC EDGAR + RSS)** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHUSSg2qCFzS2jVhTpjIDvQkA_8YtMspxtuJvcfI0XcZhYpcH7czwmPm7JfMF9u77n-POqfcmY_rITCFmZw32F9zHRK2HQ6za1SUzERay3Q2kZW2yPnUSj2DO4rpgOSm-aRsT1Thrb9Sp2m-vYQEDZYlFIwVHdIyLVdiTNkUB4oenuOVvJIIKxKLxgyb6-TvQP5OBIVli4B_ktA8A==))
   - *Takeaway:* Zero paid data APIs needed for daily/swing-horizon research pipelines.
8. **r/LocalLLaMA / r/Python — Fenix & Local Ollama + Alpaca/yfinance Architectures** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEFrGBVaZ0b-eWs5rEN2ZjClJRMzRgy1vfCjaJCWZltTAeM7tF-zG-e0PQSa9cTx2mG7c7ujmqNfgVDY-Mwb9ubUWQ15U8KLi1HWQdTw736hpyW8vF7aLnVNcrdFLUMApuXuOVAU-dLF0rqRNTcCDBtunoFrYA7ZFyw9X-5hwhFWaSxpZEY1I_iiSHI6q_-oEVnDE5zQ==) · [Thread 2](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFYKlIo7iiKPixXW9Gku2atHfmcl46OmXPoPN4MFkaD4IyGf2QI5kYllp4RkcwbRIowk9Oy6aiKXRhx5sjqhA1Ael986t0JgEO3Ef5rw3KE3d7PA=))
   - *Guardrail:* Force strict JSON/Pydantic outputs from local LLMs; hardcode stop-losses, max daily loss, and kill switches in **deterministic Python**, never in LLM prompts.

#### Cluster 2: Real Quant Benchmarks, Overfitting, Walk-Forward, Risk & Data Reality
9. **r/algotrading — Realistic 1-Year Live Bot Benchmarks (CAGR, Sharpe, Drawdown)** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFM4vi7U3IW-kfmFA8CoDUEGesq-EwKjdZ1-CtKcq57OiLWx8ybReuHQ9WpZgGSzY9vcv_i6_53Ag49kjBr5biKpAyuwgrW3h-gcbUPbr3X_gw3EfpG5gRXgNiZ2dqemSXi7z28VLBQ6G6NWIlitUGjmjIEcU3VOyhg9U6c13aNcDzJAwhxO5aS4Eo6KBATgWFHYBGxrs6WdBw=))
   - *Benchmarks:* Live retail bots realistically return **15–35% CAGR**, **15–25% max drawdown** (live DD often **1.5–2×** backtest DD!), live **Sharpe 1.0–1.5**. 200%+ smooth backtests are curve-fitted illusions.
10. **r/algotrading — Multi-Strategy Decorrelation & Low Win-Rate High-R:R Systems** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHXs2VvgRuif-OoZZ4bIP_N_JKElhP3cNB_LMvvya6urE3wL9ts6a9f0HhGb6t7jVwQ1Ug9yUvLbuoXUZXTL6LDH-P8J_bp5Kecnu3fh8etAJytHff0oGVV_DUFFw4F9ORZj3cmuo9zoVb_jUlQmh6KtmHI7BXfOSW42sFmdSWBjnR7dTWVg=))
    - *Takeaway:* Robust trend/breakout bots often win only **30–45%** of trades but make **3–7× more** on winners than losers.
11. **r/algotrading — Backtest Overfitting & Walk-Forward Optimization (WFO) Traps** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFetAmhYJKMsoz0-_euFVC4JCZK_iSxqXEp61iqFpJNXt1_LC__K7Ebb2aiIaXyLohUYvgD505Bf5OTiZMKYJhQIXpf8FPbZeBoUhcoUi-7elY8T0ptrWTC3mih1o_79XVm1aixXllMyMq65zp0qxYoqlOPV4clYIsMhckuvN39wfA4BEWzwe4HEBN_hcO9mIDY2YM09QQAZPu_yig=))
    - *Takeaway:* Repeatedly tuning parameters across WFO windows still overfits. Require **parameter plateaus**, not isolated peaks.
12. **r/algotrading — Fees & Slippage Killing High-Frequency Mean Reversion** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEBQDyZaDeH-ht23_jsrt58kMzGmuDn3od9d0yHpu3Ax0bket3NaA-1IsCMDGYe2z-dJKdmlocSih1L7U9psVAS6EVp_08m-bB_y76La6PjmGMc7Mkowd6FwNtvZIMkpoNv4ls6ms8zpd_lT22mKC4mAoxdXS8fCBCU0N9PC0y44sh06XlS3fkOXo-7M1O2fUq-7kr9lZWRw6HpkA==))
    - *Takeaway:* Lower-frequency **daily/4h/swing** horizons cut fee drag & API latency sensitivity by orders of magnitude vs. scalping.
13. **r/algotrading — Deflated Sharpe Ratio (DSR), Monte Carlo Bootstrapping & Trial Count** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHqamp2JFbc2yZ6XFYYbkb0gz1dZP2nZGAe7fKUapzJJ-Q98LqV5bqkp1Ooy0Z8LpGvZ4Auqxt7Vg08yEQh-JPkiofzHRedEJSHEs-M4Ke1pORq9Z5E7BZIoFtkYiF8TnQ7npV3GQY9cU7z-2tpj2Hl_K83JUrNVQyFNFlz7pMJr1g_PePN_WV_WAmz749rBxMo1lyx))
    - *Math:* Implement López de Prado's DSR in `scipy.stats` to penalize testing 100s of parameter variations.
14. **r/algotrading — Fractional Kelly Criterion (0.25×–0.5×) vs. Full Kelly Ruin** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFbU7agF7EwJaV9MLfUHjMFrPd9aN5ROXRHrOsIzCbEk9tauhoVQMLFoqdWn3mw6dUfA6U7N1xqb0jjOm2LiyYFweTHM5wMFEr_ODEg383cXvv5arcb-vtQXaT4a-ue-PZzH0UVMBoGj0tYzL4Y6CiLes7KA2sisTQSKp--gd6p8dEpey_B85dYyrUFvBD4r6G3Rup0cIJaHrsF))
    - *Takeaway:* Never trade full Kelly; cap sizing with Quarter-Kelly + volatility targeting.
15. **r/algotrading — Market Regime Detection (K-Means / GMM / HMM / Volatility Targeting)** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEGoukcBO0oS_6JzpASHMDX5j5ndhwISXLBaaqX3RiQdPEHsRBnIgiUeTyPuioZERwTeBXv2WPFx00KaTIVLmAmZdZU7-okk7UuLx6e_l0WuNFQMEc_yCMb7AU57tD1DyUPOqJFuJZsHiqkYkwVpyQM84FrJMLOBxdq0KTfVChdP40vIRfut_8my27OAzyA8nCkXbA4WuQ41tf3K4bA_SA=))
    - *Key Optimization:* This is the **real, scientific answer** to Mád's *"what if there is a big crash?"* idea: detect high-volatility/bear regimes mathematically (EWMA realized vol + 200-day SMA + drawdown gate) and **cut exposure or go to cash/T-bills**, rather than blindly YOLO-shorting with an LLM.
16. **r/algotrading — FinBERT & Public News Sentiment: Zero Alpha Left** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGst0XCOEUXOEtdB2ascM0BplcYxKCp5LsmwSPQ9Vb7V1i2VGEv8qFBjoEwaKp0ATjuOxupG_Od4YY_PEz1AS1BoX8glSXXl7FKI5NWWWD5v7rXJHuN7ElIpJuTmQBrIPQ9ClczmbgC05hWEs-LIEZDTQ8tr2u_Jf93PfpCuKgYyighSYry90YXvd75_j16tg0QS73Zdh70eV0=))
    - *Takeaway:* Save M1 RAM/compute — skip heavy local FinBERT on generic news headlines; institutions price it in milliseconds.
17. **r/algotrading — SEC EDGAR Raw Parsing (Messy XML, Actually More Signal Than News)** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQETHbLRWQWaZYLxI4teitDMuSnDWr4NBgIza-IRN_Gvr8XpZCZwVULAdKi06MZNGGYQnuBWkdY4LYD1BovJ3yk51ulaymtcHRFi4hsYppd5OXDHaM__spJ4ShxnjCfA70e3d1zrAC30uH7RjpBiCU0hv0vP0dC4aNWMe4_PR0nazgUiNZICY-0Q2y0=))
    - *Takeaway:* Pure Python string/diff checks on 8-K/10-Q/13-F anomalies beat heavy NLP hype.

#### Cluster 3: Open-Source Frameworks, Broker Gaps & German Legal/Tax Reality
18. **r/algotrading — Framework Comparison (`Freqtrade` vs `VectorBT` vs `Nautilus Trader` vs `Backtrader`)** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEQZ0SgLvasZyTXQdlQdvm4qzvd48zkEMoEdFkl64WzjZjg6-1_Azz6Z2NBv26pDAocT54qNWntPVmEUP1q_SYPnKEvVeAxJ2_EY-NonyBTZIi-wJRE_Y5JySnvAlbwu2U0B8JUgiSR7ynaf0DF4ty_f1ZHyIvKXErS3KVloeAUuEVAGVuz5GsvwxdVsxv) · [Freqtrade Review](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFARXCon0_GXmGEMADZeJZLXpdcHRiAuDZL-JJ4yHY74VCJ-kygcVYIigcxpA8qqS8hErsKa1iDG2YDTtXj5YGQlDh41V_NO2_Ne8bzxTJrNpZ4socIFin04tk1q4OshVxliR8Efht3NwRXEGNpyzHURTqZZP7UmnrH-sNHNKGiGs6L))
    - *Verdict:* Skip legacy `Backtrader`; use **`VectorBT` / pure NumPy** for fast research sweeps, **`Freqtrade`** for crypto dry-run/live, **`Nautilus Trader`** (Rust+Python) only if scaling multi-asset live later.
19. **r/algotrading — Alpaca Paper Trading Unrealistic Fill Model & IEX vs SIP Feed Gaps** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHcTKxQYSHtPfmewsA-zV52FSylvI3VwB-U99yc36JVh7BVjxR3xMG3A0RqysWnYQIWcThEwQZUOrtXAiZ2F7hhtpP8H4NH6pYHHl2KNhOx57crM9WrA88Ac5nZ5yjMYIblw17cPDjgE0ldT4oH5IVdg4VUYdVP5s9VhX9UJCAVC6f51hNrF_Tg) · [IEX/SIP Feed Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFoaJlDnK4jav2YvF7fZ0fxvfmUZRYLnRaaWCb9rUYqRdp_3Xth5JY3QrgL1xge2lnFXYqOkJxzbIF_yjxfFfUn7UiF6P-ULII79sHNXh4NVtIOPTV1pjU0lbrVv2J6LPA5gHHqKx1VFnbrrH8T0rl9MgI0BNWoAa_16YW4vS9jJEw_q0G0ry_7hy0iSSCapGgNYQ2GMU-1))
    - *Critical Warning:* Alpaca paper assumes instant 100% fills without queue priority or partial fills — add pessimistic synthetic slippage (5–15 bps) in our own Python simulator.
20. **r/algotrading — EU/German PRIIPs Blocking US Options/ETFs (SPY/QQQ) on IBKR** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF51Jyc7Kbm0nX6zaCIBFYxjo33x3vr-FBTEaIsNvLmBkuMvIfBXEnyDglq47-ZKWtTcrvyQp_yvcFE4mdOJPzAHq18QlTccRwSkwPA011rKJk0GMNtuihikom2WhLdpKXYco_dWx0-csY0txrxFEFULpBtCO8I8K0SL7LC0vP8llNQP1mxV8T17UZl5dvmmmTWzENlkyzC0vTs0Gw7))
    - *EU Reality:* German retail accounts cannot trade US-domiciled SPY/QQQ ETFs/options directly via IBKR EU (`Error 10091`). Build strategies for **UCITS ETFs, liquid individual equities, or regulated spot assets**.
21. **r/Finanzen — German BaFin, Private Asset Management vs. Gewerbe** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEgIAU2vpolnt4gD6kOahZfrIataVQW3l5X9E1Mz4LOOzMP7vebLBvTt-H9WLfAeZAFR5Be120WiBJbbxHYbzZk62ahWoALuD_gNu8fRrlLVcqFR1qp-GNNdjIfwzu8wDQPanEayFxbW4tBp9g8z6g_t3Nb7kvKFLWPN_uPgy8=) · [BaFin Licensing](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEojayacWI8yboxsCwpSG1zFxdzLgkXY8GEN0Uixf9tFfYK5kK4Ljso89b-b7bZZ9mOjOX4r9puNbsntWcq8K32mbo2vGOId4-UG7zYiWeWrCLgnwMGuG3yoLhkZkWAY1uHZGQd2psQnRzolby0-g7u8H6j4MAzkg71TJWBv41Zk1frOp0=))
    - *Rule:* Trading **100% own capital** privately = legal (private Vermögensverwaltung). Touching **other people's capital**, pooling funds, or selling automated *"buy/sell now"* signals = requires **BaFin license** (WpIG/KWG/MiFID II).
22. **r/Finanzen — Crypto Bot FIFO Tax Trap (§ 23 EStG) & Abgeltungssteuer** ([Reddit Thread](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEc824oQeb9iG4vWMmRcZysRMdoAnfOkjN0x_BFLa2O1qlSepO24b0x9xY7RhDgf6q8aV6aK8BveQOLx2fSFYpkur4NR_RjpwQ8J9ODmcoZBW20mke62wqjUkpwfHyMXn_xkJeZBoIp0ZyvdDtt2pXBYQSziL7QIOQrB-iRWlfcVJVGOU5ZEXs=))
    - *Critical Warning:* A crypto bot trading pairs on the same wallet triggers **FIFO consumption of long-term (> 1 yr) tax-free coins** AND creates thousands of tax-export rows! Never mix long-term holdings with bot accounts.

### B. Verified External / Reel-Ecosystem Audits (5 Sources)
23. **`Jakeschincariol/day-trader-skill`** ([GitHub](https://github.com/Jakeschincariol/day-trader-skill)) — Exact 11-skill repo behind viral Reels; free public data, paper-trading default, mandatory `"your yes"` gate.
24. **`TauricResearch/TradingAgents`** ([GitHub](https://github.com/TauricResearch/TradingAgents)) — LangGraph multi-agent institutional desk; supports Ollama for €0 token cost (heavy latency/RAM on 8 GB M1).
25. **`virattt/ai-hedge-fund`** ([GitHub](https://github.com/virattt/ai-hedge-fund)) — Persona committee proof-of-concept (educational/paper only, non-deterministic LLM outputs).
26. **`zubair-trabzada/ai-trading-claude`** ([GitHub](https://github.com/zubair-trabzada/ai-trading-claude)) — 16 skills + 5 parallel research agents generating PDF briefings (zero execution).
27. **Independent Creator Review of Instagram-Marketed Claude Trading Bots** ([gabormehringer.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHHeTEv_NlXDuwN8UNY-08NeskdoVCDzslaNF73Uxmt3IglZfmxUSIjEPufbe_qYt9OeyV8wEZsjaFfMuYLfGUh_or7_ZHMxebMuqKNtTHejqrmYEAOANl9fWjMtZiQozySf88LcA==)) — Confirms out-of-the-box Reel "bot skills" lack real market edge and require rigorous forward testing.

---

## 3. 100% Own-Code vs. External Dependency Matrix

| Trading System Layer | Can We Build 100% Ourselves in Python (€0)? | Exact Own-Code / Local Open-Source Stack | External Service Avoided |
| :--- | :--- | :--- | :--- |
| Historical & daily market data | **YES (100% for swing/daily)** | `yfinance` + local **Parquet/SQLite cache** + free SEC EDGAR REST API | Polygon / Bloomberg ($29–$2,000/mo) |
| Technical indicators & scanner (9 of 11 bots) | **YES (100%)** | Pure `numpy` / `pandas` (SMA/EMA, RSI, ATR, breakouts, Z-scores, relative strength) | TradingView Pro webhooks |
| Backtester + WFO + friction model | **YES (100%)** | Custom NumPy vectorized engine or `vectorbt` / `backtesting.py` with **hardcoded fees + 5–15 bps slippage + spread penalty** | QuantConnect paid tiers |
| Anti-overfitting statistical lab | **YES (100%)** | Custom Python **Deflated Sharpe Ratio** (`scipy.stats`), **Monte Carlo bootstrap** (5,000 paths), parameter-plateau heatmap | Institutional quant suites |
| Regime filter (crash protection) | **YES (100%)** | Pure Python **EWMA realized volatility + 200-SMA trend gate + max drawdown circuit breaker** (auto-flatten to cash) | Paid macro signal services |
| Position sizing & hard risk engine | **YES (100%)** | Custom Python **0.25× Fractional Kelly + ATR volatility targeting + hard stop-loss + daily loss kill-switch** | Third-party risk platforms |
| Qualitative filing/news digest (optional) | **YES (100%, 1×/day max)** | `ollama` with **`qwen2.5:3b` Q4** (~2 GB RAM — safe on M1 8 GB!) producing strict JSON **only** on top 3–5 pre-filtered candidates | Claude/OpenAI API ($100–$400/mo) |
| Audit ledger & tax-export journal | **YES (100%)** | Local `sqlite3` double-entry trade ledger (timestamps, fill price, slippage, fees, CSV export for German tax prep) | Paid trade journals / Koinly tiers |
| Paper trading simulator | **YES (100%)** | Our own pessimistic local Python fill simulator **OR** Alpaca Paper Sandbox (strictly to verify order-state API plumbing) | Paid simulation platforms |
| **Live exchange / broker clearing** | **NO (External)** | Regulated broker (**IBKR EU / Trade Republic / Alpaca**) or regulated EU exchange — **mandatory by law** | Cannot replace exchange clearing |
| **Millisecond L2 order-book / institutional edge** | **NO (External)** | Do not compete in HFT/scalping! Win on **low-frequency swing/regime-adaptive allocation** where speed isn't the bottleneck | Colocated tick feeds ($1k+/mo) |
| **Trading capital & legal license** | **NO (External)** | Strict **€0 paper R&D**; if ever live, strictly **personal own money only** (separate from Mád — no pooling without BaFin license!) | Never evade BaFin |

**Verdict on Autonomy:** **~90% of the entire research, scanning, backtesting, statistical validation, risk control, and journaling stack can be 100% custom Python on M1 8 GB for €0/month.** What Python *cannot* create out of thin air is **a genuine statistical market edge** or **regulated broker execution**.

---

## 4. Maximum-Efficiency, €0 Self-Built Architecture (Tailored for M1 8 GB)

Instead of heavy Docker + LangGraph + 11 LLM agents burning RAM and tokens, build a **single lightweight pure-Python package** (`tradebot-rd`, ~500–800 LOC) running once per day (after US/EU close) via local `cron`/`launchd`:

```text
[1] DATA INGEST (yfinance + SEC EDGAR REST -> local Parquet/SQLite cache)     ~2s · 0 tokens
        ↓
[2] DETERMINISTIC SCANNER (NumPy: momentum, breakout, mean-rev, ATR, RS)      <1s · 0 tokens
        ↓
[3] REGIME GATE (200-SMA + EWMA vol spike -> RISK_ON / REDUCE / CASH)         <1s · 0 tokens
        ↓
[4] FRICTION-AWARE RISK ENGINE (0.25x Kelly, hard stop, max DD kill-switch)   <1s · 0 tokens
        ↓
[5] OPTIONAL DAILY AI REVIEW (top 3–5 only -> local Ollama qwen2.5:3b JSON)   ~10s · €0
        ↓
[6] PESSIMISTIC PAPER SIMULATOR + SQLite Ledger (10 bps slippage + fees)      <1s · €0
        ↓
[7] 60–180 DAY FORWARD BENCHMARK (Must beat Buy-&-Hold + Sharpe > 1.0 + DD<20%)
```

### Concrete Edge-Testing Strategy Candidates (Zero-Hype Starting Set)
Focus on **slow, liquid, well-documented edges** where a 1-person Python developer isn't competing against Citadel:
1. **Dual Momentum / Time-Series Trend (Crash-Defensive):** Hold broad liquid equity index (or UCITS ETF proxy) when `Price > SMA(200)` and realized vol < threshold; rotate to cash/bond proxy during crash regimes — *directly delivers Mád's "protect during crashes" goal without risky leveraged shorting.*
2. **Low-Frequency Breakout with ATR Trailing Stop:** Classic Turtle-style daily breakout (30–40% win rate, 3–5× reward-to-risk) with strict portfolio volatility targeting.
3. **SEC Filing Anomaly Scanner (Research Only):** Pure Python diff detector flagging sudden 8-K refilings, auditor changes, or extreme insider-buy clusters (human-reviewed, zero auto-execution).

### Hard Promotion Gates (Paper → Micro-Live Decision)
No strategy touches **€1 of real money** unless ALL 5 pass:
1. **Out-of-sample Walk-Forward:** Positive net return after fees + 10 bps slippage across ≥ 2 distinct market regimes (bull + 2022-style bear).
2. **Deflated Sharpe Ratio (DSR) > 0.95** (accounting for total strategies/parameters tried).
3. **Monte Carlo 95th-percentile Max Drawdown < 25%** (5,000 bootstrapped paths).
4. **90+ days live forward paper trading ("no reset")** beating a simple MSCI World buy-and-hold on a **risk-adjusted basis (Sharpe/Calmar)**.
5. **Legal separation:** Strictly personal capital, personal broker account, **zero pooled funds**, **zero sold signals**, separate clean tax wallet (never trigger crypto FIFO on long-term holdings).

---

## 5. Honest Verdict vs. Option 2 (Clipping)
- **Fastest €0 → €5,000/mo path:** **Option 2 (Clipping)** — zero market risk, zero capital required, zero BaFin/PRIIPs/FIFO traps, feedback in 14 days.
- **Role of Tradebot R&D:** Build as a **disciplined, slow, €0 personal quant lab** (4–6 hrs *after* Clipping generates proof of revenue) — never as a "crash get-rich-quick" shortcut with Mád's savings.
- **Why this protects you both:** Mád already turned €3,000 → €800 chasing crypto dips. Building an unproven live bot risks repeating the exact same loss faster. Running a ruthless, friction-adjusted, 0-token Python lab protects capital and teaches real quantitative engineering.

---

## 6. Cross-Platform Scan: MDN Web Docs, Medium (2020–2026), Hacker News, YouTube, Facebook, Snapchat & X

> **Platform Indexing Transparency:** X (`x.com`), Facebook (`facebook.com`), and Snapchat (`snapchat.com`) block deep individual post indexing behind login walls. Findings below cite **verified MDN Web Docs, Medium engineering post-mortems, Hacker News quant discussions, TRM Labs cybercrime investigations, and verified YouTube analyses** — zero fabricated post URLs.

### A. MDN Web Docs — Client-Side Real-Time Financial Telemetry & Crypto Security
If we ever add a lightweight zero-server web dashboard for our `tradebot-rd` ledger/signals, MDN standardizes the exact production primitives:
- **MDN `WebSocket API`** ([WebSocket](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGuXpfsGpNa3t4aQYa-h35JJdI2419VbDVcp0ZEquL62PegjAmIrMGJrPeaWZ28IGVtZ21N6I80BOJLWteH3es26qBsy7yD8v1JOHcpSeGw4NNIMz2AvQkX8pRCh9ZXd0ibprrDVhTvy6JNs8S3y8sCSDhulA==)) — Low-latency full-duplex feed (note `WebTransport` as modern backpressure-aware alternative).
- **MDN `Web Workers API`** ([Web Workers](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGu2uBSExIUAeZCnYHz73NShNPJqd0jsEWIlMvvFwVftu_KxlD33bLedLuoClGKqFHiVrEkb47MpPtBbzM9R_rTJBa1e4HnoYzD2y8qk_SQEiy_RrtJ15_gyfb6bXFRMLOUnvJ6N7iFutQrSqQg0IOqZIfYmsI=)) — Offloads tick parsing/indicators off the UI thread to prevent jank & dropped frames.
- **MDN `Streams API`** ([Streams](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGTvAZEaAhUcr2P4O7dgI-3-zn2cGzZVHDwXmx4sttWMbIIvv0vE_M7o6L4u0PcKKsgWyMnRcTMTL8dcpqUOqTBW7se5xjQRWeAxsl_95PTU1ctHskMgMsotGAlQPu254Q2BxJKqBDvwzwfSGIy9U6t8g==)) — `ReadableStream`/`WritableStream` backpressure handling for continuous data bursts.
- **MDN `SubtleCrypto` (HMAC-SHA256)** ([SubtleCrypto](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH_9qwwM06BmF4OsMgG0CMW5iCxQV2h_-afQR9R4Ki-2o_MDNaeMPZoMpFYzLMqPhInyWj61pAcbywR_3UHAaLV-dJ3ymbur9vzxNPczqcJ0E3_ldBM97-J03qCdNGRv3P-GqZti_Xov0uhrbt6q2G4kh0=)) — Native hardware-speed HMAC request signing/verification inside workers (zero third-party crypto bloat; still never expose live broker secret keys in browser client code!).

### B. Medium Articles — Old vs. New Quantitative & Claude Post-Mortems (2020–2026)
- **Prompt-Driven Overfitting Warning:** *"I Used Claude to Build Trading Strategies. Here's Why I Stopped Trusting My Own Backtests"* ([Medium](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEriHXx4YSUYek6E1WH1SXIQkfV1lupfQfMN8yffjRD9ZWtGbBbaEUPwM9e5Wa3LpE5NoFC-MgDDHZPAkmRTjwp6umzFjmCyIGNWibEnncYYzDDww7893T9udD7rjUBBKjkp463YgFNZiwvHRM97OYUo_3H4ofdX-n9dP2iD7yMvSKrX2Ozy3RDAD4OS2rjbqY6E_dJ_0q1wPWDhx-dqULaJjfdD9rkw-0Mwm40Ho6nmmYPpyPejOFALTgnaQ==)) — Iteratively asking an LLM *"improve win rate / cut drawdown"* silently curve-fits history and collapses out-of-sample.
- **Spec-Driven JSON Compiler Pattern:** ([Medium](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEa1pKqic2Nz9scHzkdZ-b12D49ne1Db7y1ueYTCmMsg8wcDbrsaFlNTekX3kIsr22SKNVY0M6G02Obv4cAOKLXZ5mlAg4BHV10Zwl0mQQqAcbylBENH6cyeYLnLt80E6KBVLJhDfQhkE0Gn63KCtwLMlS9s34jTzToTDOTczpRDy8_BWewm0uyWm75NgJTSa16UxNzjs1evjTuPfHj_cUsYVyLs0pnhKaJ4dyHoFxCzw==)) — Force LLMs to output strict validated JSON rule specs into a **locked deterministic Python engine**; never let an LLM edit the optimization loop directly.
- **Dynamic Slippage & Regime-Shift WFO:** ([Medium — WFO](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGcWesiK19DlQtLAVoQAB_xbKQaAIPYGGAXnwIuaePHaOEgeKEp0DqS2mzWct_vTY2Wb3eZaaonlhQdUAZfzcvQu3OrG2JHffsZNGCe5ji7YHmeYzetCXPrx3tMi7Lkh3xtDTdu6uZ54NPM5Hro3WTJF03Nlo4seaUVcmXerX8CWxPVNi1qJAx-w054Ia9K3Yn76iA-jxVIr91F4VhCN3vF) · [Medium — Volatility Slippage](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHtYqdJiT_-tTUQGq0GAxoCmGeV2AYyhwol0Cku6zqFKRH9ertEIumIjsU2SY_Do8eizdCuvl-Bsc-FcjtxJNH6vEy-9o2E6PEeGU2x5H3EdbVTk722mWP4eK7GU04ozLyZNPh86ceNFqKP5kJUNKidGcl8PqZUVGtlJxhq8K81FF0-x--9NeIY3r7S5rscnqPuquG0yjeiUithzHgG6vC6WF6tS_YJxWC7JcCGuzmCO5i9lbO5eFwuOA==) · [Medium — Point-in-Time](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGkK-t7_zGe_bncybW--0uDxNicVaTxdpMGNxu129tAgOLgcUIS-lbiu_akI2hDVQKLWxvxuS76RWDqi3qfbOJV2jk_PHGwwqduXs_tQU3-Hbf9Z3--QhLwrf4NNY-vDRkGFFEMLSRprw3fKJfBonJDJw2GYAeOkXLLx_PU26pivdrs6CC9JXqtCmOQPLeO4f4P19nnfo3mWdpaBrmuZ_aYTewgAPqySCpaMyl8pXvMov7cL0cVsDoWPgLSLp-JD0ZB_A==)) — Scale slippage dynamically with volatility/volume and enforce strict point-in-time timestamps across post-2020 bull/inflation/rate-hike regimes.

### C. Hacker News (`news.ycombinator.com`) — Engineer Consensus on Multi-Agent AI Bots
- **Zero-Sum & Multi-Agent Complexity Critique:** ([HN Thread 1](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHF5P_yogIsEINrbB5aNouxmTynJZliNjuLtzCtqJecgi8DCkWmQnEplGaDUeKQJ6ZRNVY7OiUjEFv5ZAJHGunWzzN1_4qG8XvHVNSP50sdGg5lmiT5YenMH3JqOfIGV3dP5c=) · [HN Thread 2](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGxk0f7CZ-TA6Y5OYBfRaJCnkeU9q9ek2R0oEt81HeOQnpPZG6pS3VsLkIIveE1BDefl7Ti1cNF_FeZSCrQBdmWoCH3UErET8c80R0CMoMl4Hk0mzbEJ2H3IUFsZv-i1m3M=) · [HN Thread 3](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE4rNYgDQNn-dwKUJ3ZJ5U_dlNE6cj7FTOPtcOmaTic5yAC58y22EvM69Hlm5dtNE4jqa1ABaqEg8WBRCEnYSQ8ZtyKaxC36SxLuzbyrM927DpHjydVsBFBU7Y7Z05-uFyXAAg=)) — Multi-agent setups mainly inflate token burn and complexity; public signals get arbitraged instantly; clean data & leak-free OOS testing matter 10× more than LLM "reasoning."
- **Pragmatic Winner Pattern:** ([HN — Natural Language to Deterministic Bot](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFVnQC_VVNmYytbzA8t20MYmInzEbfqV3GpJgNGJKVma_EXpz3iT0UFSxr5rewz5_R_J6VzynfqSVXlh2kxCSQFSAB-b8hGD1OVPdl3xFp7SabSLz3l4oyjRH0-UjOf2ieZ6i4=)) — Translate plain-English thesis into deterministic rules + backtest + strict API boundary.

### D. YouTube, Facebook & Snapchat — Active "Claude AI Trading Bot" Scam Alert
- **TRM Labs Cybercrime Investigation — Fake "Claude Arbitrage Bot" Self-Drainer Scams:** ([TRM Labs](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHOK-c2TKnnOxvktL6SF3lh13A_gbZza3Kk8FDp4o93tGAGfg5EGMw_z_IwKXo7_x3I1yJIZMoW3SEK-8imavo4Vpy2oZiVzLVSSh8e_rdAbkEKeQYOxEgQR9YKl1XC3000aPWeJMB-beKe6F8faHgLhu9c83iMZBq5jVDT-7fFhNI3A8y5BKdvmTZ7YK5SOIltVPBijSkQiZmBbC14wGYj8Q==) · [AirdropAlert](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG-Q6ni1jl9ALI6s27bYDu1vH23XerH9lBKTkxp4AMDhJmbRgxQ_eywQbwYrtVSzjkpWVXK0aA5Q6h_ih44ANp43R6aSVgzecDiByQcA4spRcd6Sy_Rbr-jZ-_et34uzYkyYXytJh99x5p9PioA))
  - *Threat Vector (YouTube tutorials + Facebook/Snapchat ads):* Lures victims using Anthropic's Claude brand name to paste opaque Solidity smart-contract code into fake compilers and fund it themselves. Because the user deploys & funds the contract, wallet phishing warnings fail — funds are drained straight to mixers.
  - *Hard Rule for You & Mád:* **NEVER** copy-paste smart-contract or broker code from any YouTube/Facebook/Instagram/Snapchat tutorial, **NEVER** compile code on a linked third-party website, and **NEVER** send crypto to "activate" a bot.
- **Viral "88% Win Rate" Teardown:** ([YouTube Analysis](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFeAJLdkSoAZoarqbdHMM69pwG18u5px5K8XsCvX8CwAbGIhxGdPu3L7v8d35q7Eq3v2WGqtewTanMf4ToHaN-Dyyfjbi3gcHXoFouvALpPDa1v2cSClnps7X-S89Z4cZ_p) · [Tessera Trades](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG-mFg-1kuL89OfsSVeD86UKz6tBz-L3PJASmGBJUzS9uPYsfuiH3rGG92IetbyPvkU1qK5S1gnEt9BH0x4J7AuBh-wS51gOIzQ5_4vwOEcZyPGEk8RZ-m57VEsIFxzjIkaiXyPS_nuMvhrl5_AHvqXsA==)) — Strategies marketed at "+88% win rate" on 25 cherry-picked trades collapsed to **-99.9%** over thousands of real candles once fees and slippage were applied.

---

## 7. What Would Make the Lab More Useful for a Beginner (2026-12-24)

> **Transparency:** Reddit refuses automated readers, so no Reddit post was opened for this section. It relies on the 22 threads summarised in section 2 plus the sources below. Forum threads and comments were read through the official Stack Exchange and Hacker News interfaces, mostly the question and top answers rather than every reply. Many articles are vendor blogs, so they show what people ask for and are not proof.

| What came up | What was built |
| :--- | :--- |
| Results depend on the start date ([Vontobel](https://am.vontobel.com/insights/backtesting-gone-wrong), [Zerodha](https://zerodha.com/varsity/chapter/rolling-returns/)) | "Was it a lucky start?", and a fair common start for rule and holding |
| A rule that needs one exact number is probably overfitted (section 2 no. 11, [Backtrex](https://backtrex.com/en/blog/common-backtesting-mistakes), [Palomar](https://portfoliooptimizationbook.com/book/8.2-seven-sins.html)) | "Does it need the exact setting?" |
| Beginner tools show regular savings ([Stoculator](https://stoculator.com/portfolio-backtesting)) | "What it would mean in euros" |
| Paper trading leaves out the feeling of deciding ([CMC Markets](https://www.cmcmarkets.com/en-gb/trading-strategy/what-is-paper-trading), [OANDA](https://www.oanda.com/us-en/skills-and-insights/education/paper-trading-for-day-traders/)) | "Practice: own it or wait?" |
| Costs and frequent trading hurt private investors ([UC Berkeley](https://newsroom.haas.berkeley.edu/individual-investors-see-red-prof-terry-odean-finds/)) | Costs stay in every result, including the practice round |

**Other articles read in full:** [Portfoliometrics](https://portfoliometrics.net/best-portfolio-backtesting-tools), [QuantScrips](https://dev.to/quantscrips/5-backtesting-mistakes-that-cost-traders-thousands-4icg), [NYDAR](https://dev.to/nydartrading/backtesting-your-strategy-here-are-7-mistakes-that-invalidate-your-results-13hk), [LuxAlgo](https://www.luxalgo.com/blog/backtesting-traps-common-errors-to-avoid/), [A Wealth of Common Sense](https://awealthofcommonsense.com/?p=26570), [CFA Institute 2016](https://rpc.cfainstitute.org/blogs/enterprising-investor/2016/dumb-alpha-tactical-errors), [CFA Institute 2022](https://rpc.cfainstitute.org/blogs/enterprising-investor/2022/technical-analysis-revisited-moving-averages-above-average-returns), [arXiv 2412.14361](https://arxiv.org/html/2412.14361v1), [Investing.com](https://www.investing.com/academy/trading/what-is-paper-trading/), [etf.capital on German ETF tax](https://etf.capital/etf-steuern/).
**Read in part:** Zerodha (above), [QuantInsti](https://blog.quantinsti.com/ways-trading-strategy-fail), [justETF](https://justetf.com/de/etf-steuerrechner.html), [Finanztip](https://www.finanztip.de/blog/etfs-steuereinfach-braucht-es-nicht-mehr).

**Forum threads (16):** [Dollar cost averaging - Should I still do it if I have a large pile of cash now?](https://money.stackexchange.com/questions/92072/dollar-cost-averaging-should-i-still-do-it-if-i-have-a-large-pile-of-cash-now); [Does dollar-cost averaging just means taking risk later?](https://money.stackexchange.com/questions/99074/does-dollar-cost-averaging-just-means-taking-risk-later); [Lump Sum Investing vs. Dollar Cost Averaging (as a Long Term Investor)](https://money.stackexchange.com/questions/33998/lump-sum-investing-vs-dollar-cost-averaging-as-a-long-term-investor); [Analysis of Valuation-Informed Indexing?](https://money.stackexchange.com/questions/10377/analysis-of-valuation-informed-indexing); [Over what time frame should we evaluate whether an active trading strategy is successful?](https://money.stackexchange.com/questions/115898/over-what-time-frame-should-we-evaluate-whether-an-active-trading-strategy-is-su); [Here is an approach for measuring Data Snooping; is it new?](https://quant.stackexchange.com/questions/16611/here-is-an-approach-for-measuring-data-snooping-is-it-new); [Backtest overfitting - in-sample vs out-of-sample](https://quant.stackexchange.com/questions/50806/backtest-overfitting-in-sample-vs-out-of-sample); [why does Cross Validation *not* solve Backtest overfitting?](https://quant.stackexchange.com/questions/65539/why-does-cross-validation-not-solve-backtest-overfitting); [PBO algorithm "The Probability of Backtest Overfitting" paper](https://quant.stackexchange.com/questions/75833/pbo-algorithm-the-probability-of-backtest-overfitting-paper); [How to validate statistical significance for a low-frequency crypto strategy (n≈25) with highly correlated assets?](https://quant.stackexchange.com/questions/85698/how-to-validate-statistical-significance-for-a-low-frequency-crypto-strategy-n%e2%89%88); [Does the sign of a walk-forward candidate’s OOS P&L measure selection quality, or mostly the test period’s level?](https://quant.stackexchange.com/questions/85893/does-the-sign-of-a-walk-forward-candidate-s-oos-pl-measure-selection-quality-o); [Simple Moving Average Backtest: Cumulative Return too high](https://quant.stackexchange.com/questions/25472/simple-moving-average-backtest-cumulative-return-too-high); [Best practices for using LLM coding assistants safely in quant research](https://quant.stackexchange.com/questions/85456/best-practices-for-using-llm-coding-assistants-safely-in-quant-research); [We built 19 Borsa Istanbul research systems but still cannot prove a real trading edge — what are we missing?](https://quant.stackexchange.com/questions/85734/we-built-19-borsa-istanbul-research-systems-but-still-cannot-prove-a-real-tradin); [Show HN: Quantblocks - Backtest your trading strategies](https://news.ycombinator.com/item?id=4552914); [Show HN: TrendFi – I built AI trading signals that self-optimize](https://news.ycombinator.com/item?id=44291681).

**Hacker News comments (24):** [14362993](https://news.ycombinator.com/item?id=14362993), [27417184](https://news.ycombinator.com/item?id=27417184), [9566733](https://news.ycombinator.com/item?id=9566733), [29816395](https://news.ycombinator.com/item?id=29816395), [10065959](https://news.ycombinator.com/item?id=10065959), [46164488](https://news.ycombinator.com/item?id=46164488), [5765866](https://news.ycombinator.com/item?id=5765866), [5439437](https://news.ycombinator.com/item?id=5439437), [9856990](https://news.ycombinator.com/item?id=9856990), [6834190](https://news.ycombinator.com/item?id=6834190), [43737912](https://news.ycombinator.com/item?id=43737912), [7648446](https://news.ycombinator.com/item?id=7648446), [39843570](https://news.ycombinator.com/item?id=39843570), [14360467](https://news.ycombinator.com/item?id=14360467), [5107504](https://news.ycombinator.com/item?id=5107504), [991737](https://news.ycombinator.com/item?id=991737), [24030008](https://news.ycombinator.com/item?id=24030008), [31303119](https://news.ycombinator.com/item?id=31303119), [48010947](https://news.ycombinator.com/item?id=48010947), [38221397](https://news.ycombinator.com/item?id=38221397), [35010704](https://news.ycombinator.com/item?id=35010704), [26492659](https://news.ycombinator.com/item?id=26492659), [13850580](https://news.ycombinator.com/item?id=13850580), [36550839](https://news.ycombinator.com/item?id=36550839).
