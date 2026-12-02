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
    <a href="#live-dashboard">Live Dashboard</a> &nbsp;&bull;&nbsp;
    <a href="#feature-highlights">Features</a> &nbsp;&bull;&nbsp;
    <a href="#architecture-pipeline">Architecture</a> &nbsp;&bull;&nbsp;
    <a href="#quick-start">Quick Start</a> &nbsp;&bull;&nbsp;
    <a href="#configuration">Configuration</a>
  </p>
</div>

> [!TIP]
> **100% Python Standard Library — Zero External Dependencies:** Runs locally on `http://127.0.0.1:8765` with no `pip install`, no API keys, and ~3–5 second parallel market-wide startup.

---

## Live Dashboard

<p align="center">
  <img src="assets/preview.png" alt="Stock Pro Desk Live Dashboard" width="100%">
</p>

---

## Feature Highlights

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>2-Stage Market-Wide Screener</h3>
      Discovers high-volume movers across <strong>2,200+ listed equities</strong> on launch and filters for multi-timeframe trend continuation (<code>Prev Green</code> + <code>20/40-DMA</code> + <code>Above VWAP</code> + <code>9/21 EMA</code>).
    </td>
    <td width="50%" valign="top">
      <h3>60-Day Historical ORB Backtest</h3>
      Automatically computes <code>09:15–09:30 IST</code> Opening Range High/Low and backtests the exact <code>2R Target</code> vs <code>1R Stop</code> setup across the past 60 trading sessions (<code>60d ORB Win%</code>).
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>RVOL, RSI(14) &amp; Fundamentals</h3>
      Scores time-of-day adjusted <strong>Relative Volume (RVOL)</strong>, 5-minute <strong>RSI(14)</strong>, <strong>Market Cap</strong>, <strong>ROE%</strong>, <strong>Revenue Growth</strong>, and <strong>Sector</strong> tags to prevent over-concentration.
    </td>
    <td width="50%" valign="top">
      <h3>Interactive Hover Guides &amp; Alerts</h3>
      Smooth glassmorphic <code>i</code> hover popovers explain every indicator on the spot, paired with Web Audio chimes and toast alerts when a <code>WAITING</code> stock breaks above OR High.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Monte Carlo &amp; 5x MIS Fee Engine</h3>
      Simulates <strong>2,000 intraday price paths</strong> for target vs. stop probabilities and calculates exact brokerage, STT, SEBI, stamp duty, exchange fees, and GST across <strong>7 Indian brokers</strong>.
    </td>
    <td width="50%" valign="top">
      <h3>Persistent Watchlist &amp; CSV Export</h3>
      Search by full company name or ticker to save custom stocks in the <strong>User Added Script</strong> tab with 1-click removal, or export all setups to Excel-ready <code>.csv</code>.
    </td>
  </tr>
</table>

---

## Architecture Pipeline

<p align="center">
  <img src="assets/architecture.png" alt="Stock Pro Desk Pipeline" width="100%">
</p>

---

## Quick Start

Requires **Python 3.9+** (standard library only).

```bash
git clone https://github.com
cd stock-pro-desk/trader
python3 nse_engine.py
```

Your default browser opens **`http://127.0.0.1:8765`** automatically once the scan completes.

---

## Project Structure

```text
├── README.md
├── LICENSE
├── assets/
│   ├── banner-v2.png
│   ├── preview.png
│   ├── architecture.png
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
<summary><strong>Click to expand <code>trader/config.json</code> settings</strong></summary>
<br>

| Key | Default | Purpose |
| :--- | :--- | :--- |
| `capital_inr` | `100000` | Account capital in INR for 1x CNC &amp; 5x MIS margin sizing. |
| `max_risk_inr` | `1000` | Maximum rupee loss allowed per trade if the 1R stop is hit. |
| `top_n` | `25` | Number of top-ranked setups shown in the main screener list. |
| `screener_pool_size` | `50` | Number of market-wide movers analyzed in parallel on launch. |
| `min_rvol` / `max_rsi` | `1.1` / `78.0` | Minimum time-matched Relative Volume and maximum 5m RSI(14) cap. |
| `require_daily_uptrend` | `true` | Enforces price above 20-DMA and 20-DMA aligned above 40-DMA. |
| `require_above_vwap` | `true` | Enforces live price trading above session cumulative VWAP. |
| `require_ema_bullish` | `true` | Enforces 9-period EMA above 21-period EMA on 5m candles. |
| `user_scripts` | `[]` | Persists tickers added via the UI into the <code>User Added Script</code> tab. |

</details>

---

> [!CAUTION]
> **Disclaimer:** Stock Pro Desk is built strictly for educational, research, and technical-analysis purposes. It does not constitute financial or investment advice. Always verify order sizing and risk before trading live capital.
