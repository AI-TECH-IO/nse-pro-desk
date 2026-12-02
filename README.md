cat << 'EOF' > ~/Desktop/"GITHUB REPO"/Trader/README.md
<p align="center">
  <img src="assets/banner.png" alt="Stock Pro Desk Banner" width="100%">
</p>

<p align="center">
  <img src="assets/badge-python.png" alt="Python 3.9+">
  <img src="assets/badge-deps.png" alt="Zero Dependencies">
  <img src="assets/badge-market.png" alt="NSE India">
  <img src="assets/badge-stream.png" alt="Live 3s Stream">
</p>

# Stock Pro Desk — Market-Wide Screener, 15m ORB & Intraday Analytics Desk

A zero-dependency Python + HTML5 local trading desk for **Indian equities (NSE/BSE)**, combining a **2-stage market-wide screener**, **RVOL & RSI(14) momentum scoring**, **historical daily trend + company fundamentals**, real-time **3-second tick streaming**, **15-minute Opening Range Breakout (ORB)** detection, **5-minute candlestick + VWAP** charts, **Monte Carlo** simulation, **1-click CSV export**, and an exact **Indian broker fee & tax calculator** (5x MIS / 1x CNC).

## Key Features
- **2-Stage Market-Wide Screener:** Scans active movers across 2,200+ listed equities in parallel on launch (~3–5 seconds), filtering for stocks that closed green yesterday (`Prev% > 0`), hold a daily uptrend (**20-DMA > 40-DMA**), and show bullish intraday continuation (**above VWAP**, **9 EMA > 21 EMA**, **RVOL**, and **RSI(14)**).
- **Company Fundamentals & Technical Bar:** Displays live **Relative Volume (RVOL)**, **RSI(14)**, **20-DMA**, **Market Cap**, **ROE%**, **Revenue Growth**, **Trailing P/E**, and composite **Momentum Score** for every stock.
- **Company-Name Search & Persistent User Watchlist:** Search by company name (e.g., *State Bank*, *Tata*, *Mazagon*) or ticker to add stocks into a dedicated, persistent **User Added Script** tab with 1-click removal (`×`).
- **1-Click CSV Trade Plan Export:** Export all screened setups, ORB levels, 5x MIS quantities, fundamentals, and momentum scores to `.csv` for Excel or journaling.
- **15m ORB Engine & Candlestick + VWAP Chart:** Automatically computes Opening Range High/Low (`09:15–09:30 IST`), entry, stop-loss, 2R target, live R:R gauge, and interactive 5m candles with cumulative VWAP.
- **Monte Carlo & Indian Broker Calculator:** Estimates 2R target vs. stop-loss probabilities from 60-day 5m returns and calculates exact brokerage, STT, exchange fees, SEBI charges, stamp duty, and GST across Zerodha, Groww, Upstox, Angel One, Dhan, Kotak Neo, and ICICI Direct.

## Project Structure
```text
├── README.md
├── LICENSE
├── assets/
│   ├── banner.png
│   ├── badge-python.png
│   ├── badge-deps.png
│   ├── badge-market.png
│   └── badge-stream.png
└── trader/
    ├── config.json
    ├── nse_engine.py
    └── template.html
```

## Quick Start
Requires **Python 3.9+** (uses Python's standard library only—no `pip install` needed).

```bash
git clone https://github.com
cd stock-pro-desk/trader
python3 nse_engine.py
```

The dashboard automatically opens in your default browser at `http://127.0.0.1:8765`.

## Configuration (`trader/config.json`)
Customize your capital, per-trade risk, top watchlist count, and screener thresholds without editing Python code:
- `capital_inr` / `max_risk_inr`: Account capital and max rupee risk per trade for automatic 1x CNC / 5x MIS position sizing.
- `top_n` / `screener_pool_size`: Number of top-ranked setups displayed (`25`) and candidate pool scanned (`50`).
- `min_rvol` / `max_rsi`: Relative Volume floor (`1.1x`) and 5m RSI(14) ceiling (`78.0`).
- `require_prev_day_green`, `require_above_vwap`, `require_ema_bullish`, `require_daily_uptrend`, `require_rvol`: Toggle individual technical filters on or off.

## Disclaimer
For educational and market-analysis purposes only. Not financial or investment advice.
EOF
echo "Revised README.md written!"

