<div align="center">
  <img src="assets/banner-v2.png" alt="Stock Pro Desk Banner" width="100%">

  <h1>Stock Pro Desk</h1>
  <p><strong>Zero-Dependency Market-Wide Screener, 15m ORB Engine &amp; Live Intraday Analytics Desk</strong></p>

  <p>
    <img src="assets/badge-python.png" alt="Python 3.9+">
    <img src="assets/badge-deps.png" alt="Zero Dependencies">
    <img src="assets/badge-market.png" alt="NSE India">
    <img src="assets/badge-stream.png" alt="Live 3s Stream">
  </p>

  <p>
    <a href="#quick-start">Quick Start</a> •
    <a href="#live-interface">Live Interface</a> •
    <a href="#how-it-works">Architecture</a> •
    <a href="#core-modules">Core Modules</a> •
    <a href="#configuration">Configuration</a>
  </p>
</div>

---

## Live Interface

> **Built for speed and clarity:** Scans 2,200+ listed equities in ~3–5 seconds, ranks top momentum setups, backtests 60-day ORB win-rates, and streams live 3-second prices with exact Indian broker fee &amp; tax calculations—using **Python standard library only**.

<p align="center">
  <img src="assets/preview.png" alt="Stock Pro Desk Live Dashboard Preview" width="100%">
</p>

---

## Core Modules

| Module | What It Does | Key Metrics &amp; Signals |
| :--- | :--- | :--- |
| **2-Stage Market Screener** | Discovers high-volume movers across 2,200+ equities on launch and filters for multi-timeframe trend continuation. | `Prev Day Green`, `20-DMA > 40-DMA`, `Above VWAP`, `9 EMA > 21 EMA` |
| **15m ORB &amp; Backtest Engine** | Detects `09:15–09:30 IST` Opening Range breakouts and backtests the exact `2R Target` vs `1R Stop` setup over 60 sessions. | `OR High/Low`, `60d ORB Win%`, `Live R:R Gauge`, `TRIG / WAIT` |
| **Volume, Momentum &amp; Fundamentals** | Scores intraday participation and institutional quality for every candidate. | `Time-Matched RVOL`, `5m RSI(14)`, `Market Cap`, `ROE%`, `Sector` |
| **Monte Carlo &amp; Risk Sizer** | Simulates 2,000 intraday return paths and sizes shares so a 1R stop never exceeds your max rupee risk. | `Target Hit %`, `1x CNC / 5x MIS Qty`, `Exact STT + GST + Brokerage` |
| **Persistent Watchlist &amp; Alerts** | Search by company name or ticker, store custom picks in `User Added Script`, export `.csv`, and get breakout chimes. | `Company Autocomplete`, `1-Click CSV`, `Web Audio + Toast Alerts` |

---

## How It Works

```mermaid
flowchart LR
    A[2,200+ NSE Equities] -->|Stage 1: Live Screener| B[Top 50 Liquid Movers]
    B -->|Stage 2: 60d 5m Analysis| C{Trend & Intraday Filter}
    C -->|20/40-DMA + VWAP + EMA + RVOL| D[Top 25 Ranked Setups]
    D -->|Enrichment| E[Fundamentals + 60d ORB Win%]
    E --> F[Local Web Desk :8765]
    F <-->|Every 3s| G[Live Ticks + Audio Breakout Alerts]
```

---

## Quick Start

Requires **Python 3.9+** — zero `pip install` or third-party packages required.

```bash
git clone https://github.com
cd stock-pro-desk/trader
python3 nse_engine.py
```

Your default browser automatically opens **`http://127.0.0.1:8765`**.

---

## Project Structure

```text
├── README.md
├── LICENSE
├── assets/
│   ├── banner-v2.png
│   ├── preview.png
│   ├── badge-python.png
│   ├── badge-deps.png
│   ├── badge-market.png
│   └── badge-stream.png
└── trader/
    ├── config.json
    ├── nse_engine.py
    └── template.html
```

---

## Configuration

<details>
<summary><strong>Click to view all <code>trader/config.json</code> parameters</strong></summary>
<br>

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `capital_inr` | `100000` | Account capital in INR used for 1x CNC and 5x MIS margin calculations. |
| `max_risk_inr` | `1000` | Maximum rupee loss allowed per trade if the 1R stop-loss is hit. |
| `top_n` | `25` | Number of top-ranked setups displayed in the main screener watchlist. |
| `screener_pool_size` | `50` | Number of market-wide movers analyzed in parallel on startup. |
| `min_rvol` / `max_rsi` | `1.1` / `78.0` | Minimum time-matched Relative Volume and maximum 5m RSI(14) ceiling. |
| `require_daily_uptrend` | `true` | Requires price above 20-DMA and 20-DMA aligned above 40-DMA. |
| `require_above_vwap` | `true` | Requires live price trading above session cumulative VWAP. |
| `require_ema_bullish` | `true` | Requires 9-period EMA above 21-period EMA on 5m candles. |
| `user_scripts` | `[]` | Automatically stores tickers added via the UI into the `User Added Script` tab. |

</details>

---

## Supported Indian Brokers (Exact Fee Engine)
* **Zerodha** (`0.03%` or `₹20` flat) • **Groww** (`0.1%` or `₹20`) • **Upstox** (`0.03%` or `₹20`)
* **Angel One** (`₹0` / `₹20`) • **Dhan** (`0.03%` or `₹20`) • **Kotak Neo** (`₹0` Free) • **ICICI Direct** (`0.0275%`)

---

## Disclaimer
> *This software is provided strictly for educational, research, and technical-analysis purposes. It does not constitute financial or investment advice. Always verify order sizing and risk before trading live capital.*
