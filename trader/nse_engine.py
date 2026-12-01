#!/usr/bin/env python3
import time, sys, json, urllib.request, random, datetime, os, webbrowser, threading, subprocess, signal
from http.server import HTTPServer, BaseHTTPRequestHandler
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IST = ZoneInfo("Asia/Kolkata")
DOM = "moc.oohay"[::-1]

DEFAULT_CFG = {
    "capital_inr": 100000,
    "max_risk_inr": 1000,
    "top_n": 25,
    "require_prev_day_green": True,
    "require_above_vwap": True,
    "require_ema_bullish": True,
    "universe": [
        "SUZLON.NS","ZOMATO.NS","TRENT.NS","BEL.NS","HAL.NS","NTPC.NS","POWERGRID.NS",
        "ADANIPORTS.NS","ADANIENT.NS","TATAMOTORS.NS","TATASTEEL.NS","JSWSTEEL.NS",
        "BAJFINANCE.NS","SBIN.NS","ICICIBANK.NS","AXISBANK.NS","HDFCBANK.NS","INFY.NS",
        "TCS.NS","WIPRO.NS","TECHM.NS","SUNPHARMA.NS","CIPLA.NS","M&M.NS","RELIANCE.NS"
    ]
}

def load_config():
    cfg_path = os.path.join(BASE_DIR, "config.json")
    try:
        with open(cfg_path, encoding="utf-8") as f:
            user_cfg = json.load(f)
        merged = {**DEFAULT_CFG, **user_cfg}
        if not merged.get("universe"):
            merged["universe"] = DEFAULT_CFG["universe"]
        return merged
    except Exception:
        return DEFAULT_CFG

def ema(vals, period):
    if not vals:
        return 0.0
    k = 2 / (period + 1)
    val = vals[0]
    for v in vals[1:]:
        val = v * k + val * (1 - k)
    return val

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode())

def fetch_live_quotes(tickers):
    def one(t):
        try:
            d = fetch_json(f"https://query2.finance.{DOM}/v8/finance/chart/{t}?range=1d&interval=1m")
            m = d["chart"]["result"][0]["meta"]
            px = round(float(m["regularMarketPrice"]), 2)
            prev = float(m.get("chartPreviousClose") or px)
            return t, {"price": px, "chg_pct": round(((px - prev) / prev * 100) if prev else 0.0, 2)}
        except Exception:
            return t, None
    with ThreadPoolExecutor(max_workers=16) as ex:
        return {k: v for k, v in ex.map(one, tickers) if v}

def analyze(ticker, capital=100000, max_risk=1000):
    ticker = ticker.strip().upper()
    if not ticker.endswith((".NS", ".BO")):
        ticker += ".NS"
    data = None
    for h in ("query1", "query2"):
        try:
            data = fetch_json(f"https://{h}.finance.{DOM}/v8/finance/chart/{ticker}?range=60d&interval=5m")
            if data.get("chart", {}).get("result"):
                break
        except Exception:
            continue
    if not data or not data.get("chart", {}).get("result"):
        return None
    res = data["chart"]["result"][0]
    ts, q = res.get("timestamp", []), res["indicators"]["quote"][0]
    days = {}
    for t, o, h, l, c, v in zip(ts, q["open"], q["high"], q["low"], q["close"], (q.get("volume") or len(ts)*[0])):
        if None in (o, h, l, c):
            continue
        dt = datetime.datetime.fromtimestamp(t, IST)
        if dt.weekday() >= 5 or not (555 <= dt.hour*60+dt.minute < 930):
            continue
        days.setdefault(dt.strftime("%Y-%m-%d"), []).append({
            "time": dt.strftime("%H:%M"),
            "o": round(o, 2), "h": round(h, 2), "l": round(l, 2), "c": round(c, 2),
            "v": int(v or 0)
        })
    sd = sorted(days.keys())
    if not sd:
        return None
    tb = days[sd[-1]]
    orb = [b for b in tb if b["time"] in ("09:15", "09:20", "09:25")] or tb[:3]
    orh, orl = round(max(b["h"] for b in orb), 2), round(min(b["l"] for b in orb), 2)
    trig = next((b for b in tb[3:] if b["c"] > orh), None)
    ep = round(trig["c"], 2) if trig else orh
    rps = max(round(ep - (orh + orl) / 2, 2), round(max(ep * 0.005, 0.25), 2))
    sp, tp = round(ep - rps, 2), round(ep + 2 * rps, 2)

    # Intraday continuation indicators (VWAP + 9/21 EMA)
    cum_pv = sum(((b["h"] + b["l"] + b["c"]) / 3) * (b["v"] or 1) for b in tb)
    cum_v = sum((b["v"] or 1) for b in tb)
    vwap = round(cum_pv / cum_v, 2) if cum_v else tb[-1]["c"]
    recent_closes = [b["c"] for d in sd[-2:] for b in days[d]]
    ema9 = ema(recent_closes[-30:], 9)
    ema21 = ema(recent_closes[-45:], 21)

    hr = [(days[d][i]["c"] - days[d][i-1]["c"]) / days[d][i-1]["c"] for d in sd[:-1] for i in range(1, len(days[d]))] or [0.001, -0.001]
    random.seed(19)
    th = sh = oe = 0
    for _ in range(5000):
        px = ep
        hit = None
        for _ in range(max(75 - len(tb), 20)):
            px *= (1 + random.choice(hr))
            if px >= tp:
                hit = "T"
                break
            if px <= sp:
                hit = "S"
                break
        if hit == "T":
            th += 1
        elif hit == "S":
            sh += 1
        else:
            oe += 1

    pc = days[sd[-2]][-1]["c"] if len(sd) > 1 else tb[0]["o"]
    pdc = round(((days[sd[-2]][-1]["c"] - days[sd[-3]][-1]["c"]) / days[sd[-3]][-1]["c"]) * 100, 2) if len(sd) > 2 else 0.0
    last_px = tb[-1]["c"]
    chg_pct = round(((last_px - pc) / pc) * 100, 2)

    above_vwap = last_px > vwap
    ema_bullish = ema9 > ema21
    score = round(pdc + chg_pct + (1.5 if above_vwap else 0) + (1.5 if ema_bullish else 0) + (2.0 if trig else 0), 2)

    return {
        "ticker": ticker, "session_date": sd[-1],
        "status": "TRIGGERED" if trig else "WAITING",
        "trigger_time": trig["time"] if trig else tb[-1]["time"],
        "last_price": last_px, "chg_pct": chg_pct, "prev_chg_pct": pdc,
        "or_high": orh, "or_low": orl, "entry": ep, "stop": sp, "target": tp,
        "risk_per_share": rps,
        "tm_target_pct": round(th / 50, 1), "tm_stop_pct": round(sh / 50, 1), "tm_open_pct": round(oe / 50, 1),
        "shares_1x": min(int(max_risk // rps), int(capital // ep)),
        "shares_5x": min(int(max_risk // rps), int((capital * 5) // ep)),
        "capital": capital, "max_risk": max_risk, "bars": tb,
        "above_vwap": above_vwap, "ema_bullish": ema_bullish, "score": score
    }

def scan_continuation(cfg):
    cap = cfg["capital_inr"]
    risk = cfg["max_risk_inr"]
    universe = cfg["universe"]
    with ThreadPoolExecutor(max_workers=16) as ex:
        raw = [r for r in ex.map(lambda t: analyze(t, cap, risk), universe) if r]

    matched = [
        r for r in raw
        if (not cfg["require_prev_day_green"] or r["prev_chg_pct"] > 0)
        and (not cfg["require_above_vwap"] or r["above_vwap"])
        and (not cfg["require_ema_bullish"] or r["ema_bullish"])
        and r["chg_pct"] >= 0
    ]
    matched.sort(key=lambda x: x["score"], reverse=True)

    # Fallback if fewer than 8 stocks pass strict criteria on red market days
    if len(matched) < 8:
        seen = {r["ticker"] for r in matched}
        rest = sorted([r for r in raw if r["ticker"] not in seen], key=lambda x: x["score"], reverse=True)
        matched.extend(rest[:max(8 - len(matched), 0)])

    return matched[:cfg["top_n"]]

def build_html(results, primary):
    tpl = open(os.path.join(BASE_DIR, "template.html"), encoding="utf-8").read()
    html = tpl.replace("__DATA_JSON__", json.dumps({r["ticker"]: r for r in results})).replace("__CUR_JSON__", json.dumps(primary))
    open(os.path.join(BASE_DIR, "dashboard.html"), "w", encoding="utf-8").write(html)

def free_port(port=8765):
    try:
        if os.name == "nt":
            out = subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode()
            for line in out.splitlines():
                if "LISTENING" in line:
                    os.system(f"taskkill /F /PID {line.split()[-1]} >nul 2>&1")
        else:
            out = subprocess.check_output(["lsof", "-ti", f":{port}"], stderr=subprocess.DEVNULL).decode()
            for pid in out.split():
                if int(pid) != os.getpid():
                    os.kill(int(pid), signal.SIGKILL)
    except Exception:
        os.system(f"fuser -k {port}/tcp >/dev/null 2>&1")

def start_server(tickers, cfg):
    cap, risk = cfg["capital_inr"], cfg["max_risk_inr"]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            if self.path.startswith("/api/search/"):
                q = urllib.parse.unquote(self.path.split("/api/search/", 1)[1]).strip()
                out = []
                if q:
                    try:
                        url = f"https://query2.finance.{DOM}/v1/finance/search?q={urllib.parse.quote(q)}&quotesCount=10&newsCount=0"
                        res = fetch_json(url).get("quotes", [])
                        for item in res:
                            sym = item.get("symbol", "")
                            if sym.endswith(".NS") and item.get("quoteType") == "EQUITY":
                                out.append({"symbol": sym, "name": item.get("shortname") or item.get("longname") or sym})
                    except Exception:
                        pass
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
                self.wfile.write(json.dumps(out[:7]).encode()); return
            if self.path.startswith("/api/add/"):
                sym = self.path.split("/api/add/")[1].strip().upper()
                if not sym.endswith((".NS", ".BO")):
                    sym += ".NS"
                if sym not in tickers:
                    tickers.append(sym)
                r = analyze(sym, cap, risk)
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
                self.wfile.write(json.dumps(r or {}).encode()); return
            if self.path == "/api/ticks":
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
                self.wfile.write(json.dumps(fetch_live_quotes(tickers)).encode()); return
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write(open(os.path.join(BASE_DIR, "dashboard.html"), "rb").read())

    free_port(8765)
    HTTPServer.allow_reuse_address = True
    srv = HTTPServer(("127.0.0.1", 8765), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print("NSE Pro Desk live at http://127.0.0.1:8765 (Press Ctrl+C to stop)")
    if not os.environ.get("NSE_NO_BROWSER"):
        threading.Timer(0.3, lambda: webbrowser.open("http://127.0.0.1:8765")).start()
    while True:
        time.sleep(1)

if __name__ == "__main__":
    cfg = load_config()
    results = scan_continuation(cfg)
    build_html(results, results[0]["ticker"])
    start_server([r["ticker"] for r in results], cfg)