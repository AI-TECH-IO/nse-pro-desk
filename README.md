<p align="center">
  <img src="assets/banner.png" alt="NSE Pro Desk Banner" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/Dependencies-Zero-22C55E?style=for-the-badge" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Market-NSE%20India-38BDF8?style=for-the-badge" alt="NSE India">
  <img src="https://img.shields.io/badge/Stream-Live%203s-F59E0B?style=for-the-badge" alt="Live 3s Stream">
</p>

# NSE Pro Desk — Live 15m ORB & Intraday Momentum Analytics Engine

A zero-dependency Python + HTML5 local trading desk for **NSE equities**, featuring a parallel intraday momentum scanner, real-time 3-second tick streaming, 15-minute Opening Range Breakout (ORB) detection, 5-minute candlestick + VWAP charts, Monte Carlo probability simulation, company-name autocomplete search, and an exact Indian broker fee & tax calculator (`5x MIS` / `1x CNC`).

## Key Features
- **Parallel Intraday Continuation Scanner:** Scans 80+ liquid NSE stocks in parallel at launch (~3–4 seconds), filtering for stocks that **closed green yesterday** (`Prev% > 0`) and show **bullish continuation today** (`Price > Session VWAP` and `9 EMA > 21 EMA`).
- **Company-Name & Ticker Autocomplete:** Search and add any NSE stock on the fly by typing either its company name (e.g., *State Bank*, *Mazagon*, *Tata*) or ticker symbol.
- **15m ORB Engine:** Automatically calculates Opening Range High/Low (`09:15–09:30 IST`), breakout entry, stop-loss, 2R target, and live position gauge.
- **Interactive Candlestick + VWAP Chart:** Renders 5-minute intraday candles, ORB levels, and cumulative VWAP with hover OHLC + Volume inspection.
- **5,000-Run Monte Carlo Edge Check:** Simulates intraday path probabilities (2R Target vs. Stop-Loss vs. Open) from 60-day 5m return distributions.
- **Indian Broker & Tax Calculator:** Computes exact brokerage, STT, exchange fees, SEBI charges, stamp duty, and GST across Zerodha, Groww, Upstox, Angel One, Dhan, Kotak Neo, and ICICI Direct.

## Project Structure
```text
├── README.md
├── assets/
│   └── banner.png
└── trader/
    ├── config.json
    ├── nse_engine.py
    └── template.html
```

## Quick Start
Requires **Python 3.9+** (standard library only—no `pip install` needed).

```bash
git clone https://github.com/<YOUR_USERNAME>/nse-pro-desk.git
cd nse-pro-desk/trader
python3 nse_engine.py
```

Open `http://127.0.0.1:8765` in your browser if it does not launch automatically.

## Configuration (`trader/config.json`)
Customize capital, per-trade risk, top result count, indicator filters (`require_prev_day_green`, `require_above_vwap`, `require_ema_bullish`), and the scan universe directly in `trader/config.json`.

## Disclaimer
For educational and market-analysis purposes only. Not financial or investment advice.
