cat << 'EOF' > ~/Desktop/"GITHUB REPO"/Trader/README.md
<p align="center">
  <img src="assets/banner.png" alt="NSE Pro Desk Banner" width="100%">
</p>

<p align="center">
  <img src="assets/badge-python.png" alt="Python 3.9+">
  <img src="assets/badge-python.png" alt="Zero Dependencies">
  <img src="assets/badge-python.png" alt="NSE India">
  <img src="assets/badge-python.png" alt="Live 3s Stream">
</p>

# NSE Pro Desk — Market-Wide NSE Screener, 15m ORB & Intraday Analytics Desk

A zero-dependency Python + HTML5 local trading desk for **NSE equities**, combining a **2-stage market-wide NSE screener** (2,200+ NSE stocks), **historical daily trend + company fundamentals**, real-time **3-second tick streaming**, **15-minute Opening Range Breakout (ORB)** detection, **5-minute candlestick + VWAP** charts, **Monte Carlo** simulation, and an exact **Indian broker fee & tax calculator** (5x MIS / 1x CNC).

## Key Features
- **2-Stage Market-Wide NSE Screener:** Scans active movers across 2,200+ NSE stocks in parallel on launch, filtering for stocks that closed green yesterday (`Prev% > 0`), hold a daily uptrend (**20-DMA > 40-DMA**), and show bullish intraday continuation (**above VWAP** + **9 EMA > 21 EMA**).
- **Company Fundamentals & Daily Trend Bar:** Displays live **20-DMA**, **Market Cap**, **ROE%**, **Revenue Growth**, **Trailing P/E**, and composite **Momentum Score** for every selected stock.
- **Live Company-Name & NSE Symbol Search:** Type any company name (e.g., *State Bank*, *Tata*, *Mazagon*) or ticker in the search bar to get instant NSE autocomplete suggestions and add any stock in one click.
- **Live 3s Stream & Watchlist:** Ranks your top 25 setups with real-time 3-second price updates, filter pills (`All`, `Triggered`, `Gainers`), and browser breakout alerts.
- **15m ORB Engine & Candlestick + VWAP Chart:** Automatically computes Opening Range High/Low (`09:15–09:30 IST`), entry, stop-loss, 2R target, live R:R gauge, and interactive 5m candles with cumulative VWAP.
- **5,000-Run Monte Carlo & Indian Broker Calculator:** Estimates 2R target vs. stop-loss probabilities from 60-day 5m returns and calculates exact brokerage, STT, exchange fees, SEBI charges, stamp duty, and GST across Zerodha, Groww, Upstox, Angel One, Dhan, Kotak Neo, and ICICI Direct.

## Project Structure
```text
├── README.md
├── LICENSE
├── assets/
│   └── banner.png
└── trader/
    ├── config.json
    ├── nse_engine.py
    └── template.html
```

## Quick Start
Requires **Python 3.9+** (uses Python's standard library only—no `pip install` needed).

```bash
git clone https://github.com
cd nse-pro-desk/trader
python3 nse_engine.py
```

The dashboard automatically opens in your default browser at `http://127.0.0.1:8765`.

## Configuration (`trader/config.json`)
Customize your capital, per-trade risk, top watchlist count, and screener filters without editing Python code:
- `capital_inr` / `max_risk_inr`: Account capital and max rupee risk per trade for automatic 1x CNC / 5x MIS position sizing.
- `top_n` / `screener_pool_size`: Number of top-ranked setups displayed (`25`) and candidate pool scanned (`90`).
- `require_prev_day_green`, `require_above_vwap`, `require_ema_bullish`, `require_daily_uptrend`: Toggle individual technical filters on or off.

## Disclaimer
For educational and market-analysis purposes only. Not financial or investment advice.
EOF
echo "README.md updated!"

