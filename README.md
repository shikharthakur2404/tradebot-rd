# tradebot-rd

A free, local lab for testing trading rules on real price history and following them on paper. It costs €0: no API keys, no subscriptions, no AI tokens, no broker account.

> **HARD GUARDRAIL:** Paper trading and research **ONLY**. No live orders, no pooled funds, no sold signals (Germany/EU BaFin & PRIIPs).

## Start

You need Python 3.9+ with two free packages:

```
python -m pip install numpy scipy
```

Then double-click **`Launch Tradebot Lab.bat`** (Windows) or **`Launch Tradebot Lab.command`** (macOS). It logs today's paper signals for every symbol and strategy, then opens the dashboard at http://127.0.0.1:8788.

Do that once per trading day. After 90 logged days you can judge a rule on results it could not have been fitted to. If you miss a day, the last logged position is held.

## Dashboard

New to this? Open the guide at the top of the page, and point at any **?** for a plain explanation.

- **Penny**, the helper in the corner, says what changed since your last visit, explains every number and word, and opens any fund you name. She can read her answers aloud. She is not an AI: she follows fixed rules, uses only the numbers on the page, and never tells you what to buy.
- **What each rule holds now:** every fund and rule at once, with holding beside them.
- **History:** growth, drops from the last high, and when the rule was invested or in cash. Hover, or use the arrow keys, to read any day.
- **In euros:** what a starting amount plus monthly savings would have become.
- **Was it a lucky start?** Every possible stretch of 1, 3 and 5 years, not only one start date.
- **Does it need the exact setting?** The same rule with nearby settings.
- **Practice:** 24 monthly decisions on real prices with the dates hidden, compared with doing nothing.
- **Returns by month**, the five checks, and the paper log for the selected pair. The page warns you if the daily log stops.

It follows your system's light or dark mode and loads nothing from the internet except prices.

## Your paper log is protected

- After every `paper-step`, the log is copied to the folder `tradebot-backup` in your home folder.
- If the log ever loses days, that copy is left alone and the lab tells you how to restore it.
- A price that looks false is not logged. The last logged position is held for that day.

The copy is on the same computer. Now and then, copy it to a USB stick or a cloud folder too.

## Security

- The dashboard answers only on this computer, only under its own address, and cannot place orders.
- It needs no password, API key or account, so there is nothing to steal except the paper log.
- The page may contact only this lab. Prices come from Yahoo Finance over an encrypted connection.
- Never put broker logins or API keys into this project.

## Commands

Set the path once per terminal: `$env:PYTHONPATH="src"` in PowerShell, `export PYTHONPATH=src` on macOS/Linux.

| Command | What it does |
| :--- | :--- |
| `python -m tradebot_rd.cli paper-step` | Log the latest signals (`--symbol`, `--strategy` to narrow) |
| `python -m tradebot_rd.cli dashboard` | Open the dashboard |
| `python -m tradebot_rd.cli backtest --symbol EUNL.DE` | Test all strategies on 10 years of prices |
| `python -m tradebot_rd.cli rotate` | Test monthly rotation between SXR8.DE, SXRV.DE, EUNL.DE and gold |
| `python -m tradebot_rd.cli fetch --force` | Download fresh prices |

Default symbols are Xetra listings in EUR (`SXR8.DE`, `SXRV.DE`, `EUNL.DE`, `4GLD.DE`, `IS04.DE`) plus `BTC-USD`. Any Yahoo Finance ticker works with `--symbol`.

## How to read the results

- A signal uses only finished trading days and takes effect after that day's close. Each trade costs 10 bps slippage plus 5 bps fees.
- Results start after the first 200 trading days, because the slowest rule needs them. Rule and holding start on the same day.
- **OOS** is the last 35% of the history. It is one split, not a rolling walk-forward.
- **DSR** is the chance that the result is not luck, given that 18 symbol and strategy pairs were tried.
- **MC95DD** is a bad-case loss: 5% of 5,000 reshuffled histories were worse.
- The paper log is append-only. A logged day is never changed.

## Known limits

- Yahoo Finance is free but unofficial: it can change, fail or contain wrong prices. Days without any trade are left out, because their prices can be false.
- Cash earns 0% and taxes are ignored.
- `PAPER_FORWARD_TEST_CANDIDATE` means "worth following on paper", not "profitable".
- More weak spots, and what to do about them: [IMPROVEMENTS.md](IMPROVEMENTS.md).

## Credits

The monthly returns table and the drop-from-high view follow the report layout made popular by [QuantStats](https://github.com/ranaroussi/quantstats) and [pyfolio](https://github.com/stefan-jansen/pyfolio-reloaded) (both Apache-2.0). No code was copied.

## Tests

```
python -m pytest
```

GitHub also runs them on macOS and Windows for every pull request.
