<p align="center">
  <img src="trader/assets/banner.png" alt="NSE Pro Desk Banner" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/Dependencies-Zero-22C55E?style=for-the-badge" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Market-NSE%20India-38BDF8?style=for-the-badge" alt="NSE India">
  <img src="https://img.shields.io/badge/Stream-Live%203s-F59E0B?style=for-the-badge" alt="Live 3s Stream">
</p>

# NSE Pro Desk — Live 15m ORB & Intraday Analytics Dashboard

A zero-dependency Python + HTML5 local trading desk for **NSE equities**, featuring real-time 3-second tick streaming, 15-minute Opening Range Breakout (ORB) detection, 5-minute candlestick + VWAP charts, Monte Carlo probability simulation, and an exact Indian broker fee & tax calculator (5x MIS / 1x CNC).

## Key Features
- **Live 3s Stream & Watchlist:** Tracks 25+ NSE stocks with real-time price updates, filter pills (`All`, `Triggered`, `Gainers`), instant search, and dynamic `+NSE` ticker addition.
- **15m ORB Engine:** Automatically calculates Opening Range High/Low (`09:15–09:30 IST`), breakout entry, stop-loss, 2R target, and live position gauge.
- **Interactive Candlestick + VWAP Chart:** Renders 5-minute intraday candles, ORB levels, and cumulative VWAP with hover OHLC + Volume inspection.
- **5,000-Run Monte Carlo Edge Check:** Simulates intraday path probabilities (2R Target vs. Stop-Loss vs. Open) from 60-day 5m return distributions.
- **Indian Broker & Tax Calculator:** Computes exact brokerage, STT, exchange fees, SEBI charges, stamp duty, and GST across Zerodha, Groww, Upstox, Angel One, Dhan, Kotak Neo, and ICICI Direct.

## Project Structure
```text
├── README.md
└── trader/
    ├── assets/
    │   └── banner.png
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

The dashboard automatically opens in your default browser at `http://127.0.0.1:8765`.

## Disclaimer
For educational and market-analysis purposes only. Not financial or investment advice.
