"""Zero-dependency local dashboard for tradebot-rd (http://127.0.0.1:8788)."""

from __future__ import annotations

import json
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from tradebot_rd.data import DEFAULT_UNIVERSE, fetch_symbol_bars
from tradebot_rd.engine import run_strategy
from tradebot_rd.ledger import PaperLedger

_DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="color-scheme" content="light dark" />
<title>Tradebot R&amp;D Lab — Paper-Only Quant Telemetry</title>
<style>
:root {
  --bg-light: #f8fafc; --bg-dark: #090f1d;
  --surface-light: #ffffff; --surface-dark: #111827;
  --surface-2-light: #f1f5f9; --surface-2-dark: #1e293b;
  --text-light: #0f172a; --text-dark: #f1f5f9;
  --muted-light: #475569; --muted-dark: #94a3b8;
  --border-light: #cbd5e1; --border-dark: #334155;
  --accent-light: #0369a1; --accent-dark: #38bdf8;
  --accent-text-light: #ffffff; --accent-text-dark: #082f49;
  --ok-light: #166534; --ok-dark: #4ade80;
  --warn-light: #92400e; --warn-dark: #fbbf24;
  --bad-light: #991b1b; --bad-dark: #f87171;
  --bg: var(--bg-light); --surface: var(--surface-light); --surface-2: var(--surface-2-light);
  --text: var(--text-light); --muted: var(--muted-light); --border: var(--border-light);
  --accent: var(--accent-light); --accent-text: var(--accent-text-light);
  --ok: var(--ok-light); --warn: var(--warn-light); --bad: var(--bad-light);
  color-scheme: light dark; accent-color: var(--accent);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: var(--bg-dark); --surface: var(--surface-dark); --surface-2: var(--surface-2-dark);
    --text: var(--text-dark); --muted: var(--muted-dark); --border: var(--border-dark);
    --accent: var(--accent-dark); --accent-text: var(--accent-text-dark);
    --ok: var(--ok-dark); --warn: var(--warn-dark); --bad: var(--bad-dark);
  }
}
@supports (color: light-dark(white, black)) {
  :root {
    --bg: light-dark(var(--bg-light), var(--bg-dark));
    --surface: light-dark(var(--surface-light), var(--surface-dark));
    --surface-2: light-dark(var(--surface-2-light), var(--surface-2-dark));
    --text: light-dark(var(--text-light), var(--text-dark));
    --muted: light-dark(var(--muted-light), var(--muted-dark));
    --border: light-dark(var(--border-light), var(--border-dark));
    --accent: light-dark(var(--accent-light), var(--accent-dark));
    --accent-text: light-dark(var(--accent-text-light), var(--accent-text-dark));
    --ok: light-dark(var(--ok-light), var(--ok-dark));
    --warn: light-dark(var(--warn-light), var(--warn-dark));
    --bad: light-dark(var(--bad-light), var(--bad-dark));
    scrollbar-color: var(--muted) var(--surface-2);
  }
}
* { box-sizing: border-box; }
body { margin: 0; padding: 20px; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); }
main { max-width: 1180px; margin: 0 auto; display: grid; gap: 16px; }
header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; border-bottom: 2px solid var(--accent); padding-bottom: 10px; }
h1 { margin: 0; font-size: 1.4rem; }
h2 { margin: 0 0 10px 0; font-size: 1.05rem; }
.small { font-size: 0.8rem; color: var(--muted); }
.guardrail {
  padding: 8px 12px; border-radius: 8px; border: 1px solid var(--warn);
  color: var(--warn); background: var(--surface); font-size: 0.82rem; font-weight: 700;
}
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px; }
.controls { display: flex; flex-wrap: wrap; gap: 10px; align-items: end; }
label { display: block; font-size: 0.8rem; font-weight: 600; margin-bottom: 4px; }
select, input, button {
  padding: 8px 11px; border-radius: 8px; border: 1px solid var(--border);
  background: var(--surface-2); color: var(--text); font-size: 0.88rem;
}
button { cursor: pointer; background: var(--accent); color: var(--accent-text); border-color: var(--accent); font-weight: 700; }
button.secondary { background: var(--surface-2); color: var(--text); border-color: var(--border); }
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(155px, 1fr)); gap: 10px; }
.kpi { background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; padding: 10px; }
.kpi-val { font-size: 1.18rem; font-weight: 800; margin-top: 2px; }
.ok { color: var(--ok); } .warn { color: var(--warn); } .bad { color: var(--bad); }
svg.chart { width: 100%; height: 220px; background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; display: block; }
.table-wrapper { overflow: auto; max-inline-size: 100%; max-block-size: 400px; container-type: inline-size; border: 1px solid var(--border); border-radius: 8px; }
table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.83rem; }
thead { position: sticky; inset-block-start: 0; z-index: 2; }
th, td { padding: 8px 9px; border-bottom: 1px solid var(--border); text-align: left; }
thead th { background: var(--surface-2); font-weight: 700; }
tbody th { position: sticky; inset-inline-start: 0; background: var(--surface); z-index: 1; }
@container (width < 600px) {
  table, thead, tbody, tr, th, td { display: block; }
  thead { display: none; }
  tr { border-bottom: 2px solid var(--border); }
  td[data-label]::before { content: attr(data-label) ": "; font-weight: 700; }
}
.legend { display: flex; gap: 14px; font-size: 0.8rem; margin-top: 6px; }
</style>
</head>
<body>
<main>
  <header>
    <div>
      <h1>&#128202; Tradebot R&amp;D Quant Lab</h1>
      <div class="small">€0 Local Python · Zero LLM Tokens · Real Yahoo Finance Daily History · Friction-Adjusted</div>
    </div>
    <div class="guardrail">&#9888; PAPER TRADING ONLY — No live orders · No pooled funds · BaFin &amp; PRIIPs aware</div>
  </header>

  <section class="card">
    <div class="controls">
      <div>
        <label for="sym-sel">Symbol</label>
        <select id="sym-sel">
          <option value="SPY">SPY (US S&amp;P 500)</option>
          <option value="QQQ">QQQ (Nasdaq 100)</option>
          <option value="EUNL.DE">EUNL.DE (MSCI World UCITS)</option>
          <option value="GLD">GLD (Gold)</option>
          <option value="TLT">TLT (20y US Bonds)</option>
          <option value="BTC-USD">BTC-USD (Crypto Spot)</option>
        </select>
      </div>
      <div>
        <label for="strat-sel">Strategy</label>
        <select id="strat-sel">
          <option value="regime_sma_vol">Regime SMA-200 + EWMA Vol Target</option>
          <option value="donchian_breakout_atr">Donchian 55/20 Breakout + ATR Stop</option>
          <option value="sma_crossover">SMA 50/200 Crossover</option>
          <option value="buy_and_hold">Buy &amp; Hold Benchmark</option>
        </select>
      </div>
      <div>
        <label for="slip-inp">Slippage bps/side</label>
        <input id="slip-inp" type="number" value="10" min="0" max="100" style="width:92px;" />
      </div>
      <button id="run-btn" type="button">Run Real-Data Backtest</button>
      <button id="paper-btn" class="secondary" type="button">Log Today to Paper Ledger</button>
    </div>
    <div id="eu-note" class="small" style="margin-top:8px;"></div>
  </section>

  <section class="card" id="kpi-sec">
    <h2>Telemetry &amp; Regime</h2>
    <div id="kpi-grid" class="kpi-grid"></div>
  </section>

  <section class="card">
    <h2>Equity Curve vs. Buy-&amp;-Hold (Net of Slippage &amp; Fees)</h2>
    <svg id="eq-svg" class="chart" viewBox="0 0 1000 220" preserveAspectRatio="none" role="img" aria-label="Equity curve comparison chart"></svg>
    <div class="legend">
      <span style="color:var(--accent);font-weight:700;">&#9644; Strategy (Net)</span>
      <span style="color:var(--muted);font-weight:700;">&#9644; Buy &amp; Hold</span>
    </div>
  </section>

  <section class="card">
    <h2>5-Gate Promotion Audit (Paper &#8594; Micro-Live)</h2>
    <div id="verdict-banner" style="font-weight:800;margin-bottom:8px;"></div>
    <div tabindex="0" role="region" aria-labelledby="gates-cap" class="table-wrapper">
      <table>
        <caption id="gates-cap" class="small" style="text-align:left;padding:6px 9px;">Strict anti-overfitting promotion gates</caption>
        <thead><tr><th>Gate</th><th>Status</th><th>Detail</th></tr></thead>
        <tbody id="gates-tbody"></tbody>
      </table>
    </div>
  </section>

  <section class="card">
    <h2>Persistent SQLite Paper-Trading Ledger</h2>
    <div tabindex="0" role="region" aria-labelledby="ledger-cap" class="table-wrapper">
      <table>
        <caption id="ledger-cap" class="small" style="text-align:left;padding:6px 9px;">Forward daily signals (no resets)</caption>
        <thead><tr><th>Date</th><th>Symbol</th><th>Strategy</th><th>Regime</th><th>Weight</th><th>Ref Close</th><th>Pessimistic Fill</th></tr></thead>
        <tbody id="ledger-tbody"></tbody>
      </table>
    </div>
  </section>
</main>
<script>
const $ = (id) => document.getElementById(id);
function esc(s) { const d = document.createElement("div"); d.textContent = s == null ? "" : String(s); return d.innerHTML; }

function drawEquity(eq, bench) {
  const svg = $("eq-svg");
  if (!eq || eq.length < 2) { svg.innerHTML = ""; return; }
  const all = eq.concat(bench);
  const minV = Math.min(...all), maxV = Math.max(...all);
  const span = Math.max(0.01, maxV - minV);
  const toPath = (arr) => arr.map((v, i) => {
    const x = (i / (arr.length - 1)) * 980 + 10;
    const y = 205 - ((v - minV) / span) * 190;
    return `${i === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
  svg.innerHTML = `
    <path d="${toPath(bench)}" fill="none" stroke="var(--muted)" stroke-width="2" stroke-dasharray="6 4" />
    <path d="${toPath(eq)}" fill="none" stroke="var(--accent)" stroke-width="2.6" />
  `;
}

async function runBacktest() {
  const sym = $("sym-sel").value;
  const strat = $("strat-sel").value;
  const slip = Number($("slip-inp").value) || 10;
  $("run-btn").disabled = true;
  try {
    const res = await fetch(`/api/backtest?symbol=${encodeURIComponent(sym)}&strategy=${encodeURIComponent(strat)}&slippage=${slip}`);
    const r = await res.json();
    if (!res.ok) throw new Error(r.error || "Backtest failed");
    $("eu-note").textContent = `Period: ${r.start_date} → ${r.end_date} (${r.bars} bars) · EU PRIIPs Tag: ${r.eu_tag}`;
    const fm = r.full_metrics, om = r.oos_metrics;
    const kpis = [
      ["Regime Now", r.current_regime, r.current_target_weight > 0 ? "ok" : "warn"],
      ["Target Weight", `${(r.current_target_weight * 100).toFixed(0)}%`, ""],
      ["Net CAGR", `${fm.cagr_pct}% (B&H ${r.benchmark_cagr_pct}%)`, fm.cagr_pct > 0 ? "ok" : "bad"],
      ["Max Drawdown", `${fm.max_drawdown_pct}% (B&H ${r.benchmark_max_dd_pct}%)`, Math.abs(fm.max_drawdown_pct) < 25 ? "ok" : "bad"],
      ["Sharpe / Sortino", `${fm.sharpe} / ${fm.sortino}`, fm.sharpe >= 1 ? "ok" : "warn"],
      ["OOS Return", `${om.total_return_pct}% (Sharpe ${om.sharpe})`, om.total_return_pct > 0 ? "ok" : "bad"],
      ["DSR Prob.", `${fm.dsr_prob}`, fm.dsr_prob > 0.95 ? "ok" : "warn"],
      ["MC p95 DD", `${fm.mc_p95_max_dd_pct}%`, Math.abs(fm.mc_p95_max_dd_pct) < 25 ? "ok" : "bad"],
      ["¼-Kelly Cap", `${fm.kelly_quarter_pct}%`, ""],
    ];
    $("kpi-grid").innerHTML = kpis.map(([k, v, cls]) => `<div class="kpi"><div class="small">${esc(k)}</div><div class="kpi-val ${cls}">${esc(v)}</div></div>`).join("");
    drawEquity(r.equity_curve, r.benchmark_curve);
    $("verdict-banner").innerHTML = `Verdict: <span class="${r.verdict.includes("REJECT") ? "bad" : "warn"}">${esc(r.verdict)}</span>`;
    $("gates-tbody").innerHTML = r.promotion_gates.map((g) => `
      <tr>
        <th scope="row">${esc(g.name)}</th>
        <td data-label="Status" class="${g.passed ? "ok" : "bad"}">${g.passed ? "&#10003; PASS" : "&#10007; FAIL"}</td>
        <td data-label="Detail">${esc(g.detail)}</td>
      </tr>
    `).join("");
  } catch (err) {
    $("eu-note").textContent = "Error: " + err.message;
  } finally {
    $("run-btn").disabled = false;
  }
}

async function loadLedger() {
  const res = await fetch("/api/ledger");
  const data = await res.json();
  $("ledger-tbody").innerHTML = (data.rows || []).map((row) => `
    <tr>
      <th scope="row">${esc(row.signal_date)}</th>
      <td data-label="Symbol">${esc(row.symbol)}</td>
      <td data-label="Strategy">${esc(row.strategy)}</td>
      <td data-label="Regime">${esc(row.regime)}</td>
      <td data-label="Weight">${(Number(row.target_weight) * 100).toFixed(0)}%</td>
      <td data-label="Ref Close">${row.ref_close}</td>
      <td data-label="Fill">${row.simulated_fill}</td>
    </tr>
  `).join("") || `<tr><td colspan="7" class="small">No forward signals logged yet. Click "Log Today to Paper Ledger".</td></tr>`;
}

$("run-btn").addEventListener("click", runBacktest);
$("paper-btn").addEventListener("click", async () => {
  const sym = $("sym-sel").value, strat = $("strat-sel").value;
  await fetch("/api/paper-step", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ symbol: sym, strategy: strat }),
  });
  await loadLedger();
  await runBacktest();
});

runBacktest();
loadLedger();
</script>
</body>
</html>
"""


def start_dashboard(root: Path, port: int = 8788, open_browser: bool = True) -> None:
    cache_dir = root / "data" / "cache"
    ledger = PaperLedger(root / "data" / "paper_ledger.db")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path in {"/", "/index.html"}:
                raw = _DASHBOARD_HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            if parsed.path == "/api/backtest":
                qs = urllib.parse.parse_qs(parsed.query)
                sym = qs.get("symbol", ["SPY"])[0]
                strat = qs.get("strategy", ["regime_sma_vol"])[0]
                slip = float(qs.get("slippage", ["10"])[0])
                try:
                    bars = fetch_symbol_bars(sym, cache_dir=cache_dir, range_str="10y")
                    days = ledger.unique_forward_days(sym, strat)
                    report = run_strategy(
                        sym, strat, bars, slippage_bps_side=slip, n_trials=len(DEFAULT_UNIVERSE) * 3, live_paper_days=days
                    )
                    self._send_json(200, report.to_dict())
                except Exception as exc:
                    self._send_json(500, {"error": str(exc)})
                return
            if parsed.path == "/api/ledger":
                self._send_json(200, {"rows": ledger.list_signals(limit=50)})
                return
            self._send_json(404, {"error": "Not found"})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/api/paper-step":
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}
                sym = str(body.get("symbol", "SPY"))
                strat = str(body.get("strategy", "regime_sma_vol"))
                bars = fetch_symbol_bars(sym, cache_dir=cache_dir, range_str="10y")
                report = run_strategy(sym, strat, bars)
                last = bars[-1]
                ledger.log_signal(
                    signal_date=last.date,
                    symbol=sym,
                    strategy=strat,
                    regime=report.current_regime,
                    target_weight=report.current_target_weight,
                    ref_close=last.close,
                )
                self._send_json(200, {"ok": True, "date": last.date, "regime": report.current_regime})
                return
            self._send_json(404, {"error": "Not found"})

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}"
    print(f"Tradebot R&D Lab running at {url} (Paper Trading Only)")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    finally:
        server.server_close()
