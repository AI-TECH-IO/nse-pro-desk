#!/usr/bin/env python3
import time, sys, json, urllib.request, urllib.parse, random, datetime, os, webbrowser, threading, subprocess, signal
from http.server import HTTPServer, BaseHTTPRequestHandler
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IST = ZoneInfo("Asia/Kolkata")
DOM = "moc.oohay"[::-1]

DEFAULT_CFG = {
    "capital_inr": 100000, "max_risk_inr": 1000, "top_n": 25, "screener_pool_size": 90,
    "min_volume": 300000, "min_price": 20.0, "require_prev_day_green": True,
    "require_above_vwap": True, "require_ema_bullish": True, "require_daily_uptrend": True,
    "universe": ["RELIANCE.NS","TCS.NS","HDFCBANK.NS","ICICIBANK.NS","INFY.NS","SBIN.NS","BEL.NS","HAL.NS","TRENT.NS","ZOMATO.NS","SUZLON.NS"]
}

def load_config():
    try:
        with open(os.path.join(BASE_DIR, "config.json"), encoding="utf-8") as f:
            return {**DEFAULT_CFG, **json.load(f)}
    except Exception:
        return DEFAULT_CFG

def calc_rsi(vals, period=14):
    if len(vals) <= period: return 50.0
    gains = [max(vals[i] - vals[i-1], 0.0) for i in range(1, len(vals))]
    losses = [max(vals[i-1] - vals[i], 0.0) for i in range(1, len(vals))]
    avg_g, avg_l = sum(gains[:period]) / period, sum(losses[:period]) / period
    for g, l in zip(gains[period:], losses[period:]):
        avg_g = (avg_g * (period - 1) + g) / period
        avg_l = (avg_l * (period - 1) + l) / period
    if avg_l == 0: return 100.0
    return round(100.0 - (100.0 / (1.0 + avg_g / avg_l)), 1)

def ema(vals, period):
    if not vals: return 0.0
    k, val = 2 / (period + 1), vals[0]
    for v in vals[1:]: val = v * k + val * (1 - k)
    return val

def fetch_json(url, payload=None):
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data: headers["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=10) as r:
        return json.loads(r.read().decode())

def discover_nse_universe(cfg):
    discovered = []
    try:
        payload = {"size": cfg.get("screener_pool_size", 90), "offset": 0, "sortField": "percentchange", "sortType": "DESC", "quoteType": "EQUITY",
                   "query": {"operator": "AND", "operands": [{"operator": "EQ", "operands": ["region", "in"]}, {"operator": "EQ", "operands": ["exchange", "NSI"]}, {"operator": "GT", "operands": ["dayvolume", cfg.get("min_volume", 300000)]}, {"operator": "GT", "operands": ["intradayprice", cfg.get("min_price", 20.0)]}]}}
        res = fetch_json(f"https://query2.finance.{DOM}/v1/finance/screener", payload=payload)
        for q in res.get("finance", {}).get("result", [{}])[0].get("quotes", []):
            sym = q.get("symbol", "")
            if sym.endswith(".NS") and sym not in discovered: discovered.append(sym)
    except Exception: pass
    for sym in cfg.get("universe", []):
        if sym not in discovered: discovered.append(sym)
    return discovered[:min(cfg.get("screener_pool_size", 50), 55)]

def fmt_mcap(val):
    if not val: return "N/A"
    cr = val / 1e7
    return f"₹{cr/100000:.2f}L Cr" if cr >= 100000 else f"₹{int(round(cr)):,} Cr"

def fetch_fundamentals(ticker):
    try:
        res = fetch_json(f"https://query2.finance.{DOM}/v10/finance/quoteSummary/{ticker}?modules=financialData,defaultKeyStatistics,price,assetProfile").get("quoteSummary", {}).get("result", [{}])[0]
        fd, ks, pr, ap = res.get("financialData", {}), res.get("defaultKeyStatistics", {}), res.get("price", {}), res.get("assetProfile", {})
        roe, rev_g, dte = fd.get("returnOnEquity", {}).get("raw"), fd.get("revenueGrowth", {}).get("raw"), fd.get("debtToEquity", {}).get("raw")
        pe = ks.get("trailingPE", {}).get("raw")
        roe_pct = round(roe * 100, 1) if roe is not None else None
        rev_pct = round(rev_g * 100, 1) if rev_g is not None else None
        fs = (1.5 if roe_pct and roe_pct > 12 else 0.0) + (1.0 if rev_pct and rev_pct > 5 else 0.0) + (0.5 if dte is not None and dte < 120 else 0.0)
        return {"mcap_str": fmt_mcap(pr.get("marketCap", {}).get("raw")), "roe_str": f"{roe_pct}%" if roe_pct is not None else "N/A", "rev_growth_str": f"{rev_pct:+}%" if rev_pct is not None else "N/A", "pe_str": f"{round(pe, 1)}" if pe else "N/A", "sector": ap.get("sector") or "NSE Equity", "fund_score": fs}
    except Exception:
        return {"mcap_str": "N/A", "roe_str": "N/A", "rev_growth_str": "N/A", "pe_str": "N/A", "sector": "NSE Equity", "fund_score": 0.0}

def fetch_live_quotes(tickers):
    def one(t):
        try:
            m = fetch_json(f"https://query2.finance.{DOM}/v8/finance/chart/{t}?range=1d&interval=1m")["chart"]["result"][0]["meta"]
            px = round(float(m["regularMarketPrice"]), 2)
            prev = float(m.get("chartPreviousClose") or px)
            return t, {"price": px, "chg_pct": round(((px - prev) / prev * 100) if prev else 0.0, 2)}
        except Exception: return t, None
    with ThreadPoolExecutor(max_workers=24) as ex:
        return {k: v for k, v in ex.map(one, tickers) if v}

def analyze(ticker, capital=100000, max_risk=1000, with_fundamentals=False):
    ticker = ticker.strip().upper()
    if not ticker.endswith((".NS", ".BO")): ticker += ".NS"
    data = None
    for h in ("query1", "query2"):
        try:
            data = fetch_json(f"https://{h}.finance.{DOM}/v8/finance/chart/{ticker}?range=60d&interval=5m")
            if data.get("chart", {}).get("result"): break
        except Exception: continue
    if not data or not data.get("chart", {}).get("result"): return None
    res = data["chart"]["result"][0]
    ts, q = res.get("timestamp", []), res["indicators"]["quote"][0]
    days = {}
    for t, o, h, l, c, v in zip(ts, q["open"], q["high"], q["low"], q["close"], (q.get("volume") or len(ts)*[0])):
        if None in (o, h, l, c): continue
        dt = datetime.datetime.fromtimestamp(t, IST)
        if dt.weekday() >= 5 or not (555 <= dt.hour*60+dt.minute < 930): continue
        days.setdefault(dt.strftime("%Y-%m-%d"), []).append({"time": dt.strftime("%H:%M"), "o": round(o, 2), "h": round(h, 2), "l": round(l, 2), "c": round(c, 2), "v": int(v or 0)})
    sd = sorted(days.keys())
    if not sd: return None
    tb = days[sd[-1]]
    orb = [b for b in tb if b["time"] in ("09:15", "09:20", "09:25")] or tb[:3]
    orh, orl = round(max(b["h"] for b in orb), 2), round(min(b["l"] for b in orb), 2)
    trig = next((b for b in tb[3:] if b["c"] > orh), None)
    ep = round(trig["c"], 2) if trig else orh
    rps = max(round(ep - (orh + orl) / 2, 2), round(max(ep * 0.005, 0.25), 2))
    sp, tp = round(ep - rps, 2), round(ep + 2 * rps, 2)
    daily_closes = [days[d][-1]["c"] for d in sd]
    last_px = tb[-1]["c"]
    dma20, dma40 = round(sum(daily_closes[-20:]) / len(daily_closes[-20:]), 2), round(sum(daily_closes[-40:]) / len(daily_closes[-40:]), 2)
    daily_uptrend = (last_px >= dma20) and (dma20 >= dma40 * 0.995)
    cum_pv, cum_v = sum(((b["h"] + b["l"] + b["c"]) / 3) * (b["v"] or 1) for b in tb), sum((b["v"] or 1) for b in tb)
    vwap = round(cum_pv / cum_v, 2) if cum_v else last_px
    recent_closes = [b["c"] for d in sd[-2:] for b in days[d]]
    ema9, ema21 = ema(recent_closes[-30:], 9), ema(recent_closes[-45:], 21)
    rsi14 = calc_rsi(recent_closes[-50:], 14)
    n_bars = len(tb)
    hist_vols = [sum(b["v"] for b in days[d][:n_bars]) for d in sd[-11:-1] if len(days[d]) >= n_bars]
    avg_vol = (sum(hist_vols) / len(hist_vols)) if hist_vols else cum_v
    rvol = round(cum_v / avg_vol, 2) if avg_vol > 0 else 1.0
    wins = losses = 0
    for d in sd[:-1]:
        db = days[d]
        d_orb = [b for b in db if b["time"] in ("09:15", "09:20", "09:25")] or db[:3]
        if len(d_orb) < 2 or len(db) <= 3: continue
        dh, dl = max(b["h"] for b in d_orb), min(b["l"] for b in d_orb)
        d_trig = next((idx for idx, b in enumerate(db[3:], 3) if b["c"] > dh), None)
        if d_trig is not None:
            dep = db[d_trig]["c"]
            drps = max(dep - (dh + dl) / 2, max(dep * 0.005, 0.25))
            dsp, dtp = dep - drps, dep + 2 * drps
            for b in db[d_trig+1:]:
                if b["l"] <= dsp: losses += 1; break
                if b["h"] >= dtp: wins += 1; break
    hist_win_pct = round((wins / (wins + losses)) * 100, 1) if (wins + losses) > 0 else 50.0
    hist_trades = wins + losses
    hr = [(days[d][i]["c"] - days[d][i-1]["c"]) / days[d][i-1]["c"] for d in sd[:-1] for i in range(1, len(days[d]))] or [0.001, -0.001]
    random.seed(19); th = sh = oe = 0
    for _ in range(2000):
        px, hit = ep, None
        for _ in range(max(75 - len(tb), 20)):
            px *= (1 + random.choice(hr))
            if px >= tp: hit = "T"; break
            if px <= sp: hit = "S"; break
        if hit == "T": th += 1
        elif hit == "S": sh += 1
        else: oe += 1
    pc = days[sd[-2]][-1]["c"] if len(sd) > 1 else tb[0]["o"]
    pdc = round(((days[sd[-2]][-1]["c"] - days[sd[-3]][-1]["c"]) / days[sd[-3]][-1]["c"]) * 100, 2) if len(sd) > 2 else 0.0
    chg_pct = round(((last_px - pc) / pc) * 100, 2)
    above_vwap, ema_bullish = last_px > vwap, ema9 > ema21
    fund = fetch_fundamentals(ticker) if with_fundamentals else {"mcap_str": "N/A", "roe_str": "N/A", "rev_growth_str": "N/A", "pe_str": "N/A", "sector": "NSE Equity", "fund_score": 0.0}
    score = round(pdc + chg_pct + (1.5 if above_vwap else 0) + (1.5 if ema_bullish else 0) + (1.5 if daily_uptrend else 0) + (1.5 if rvol >= 1.3 else 0) + (1.0 if 50 <= rsi14 <= 75 else 0) + (2.0 if trig else 0) + fund["fund_score"], 2)
    return {"ticker": ticker, "session_date": sd[-1], "status": "TRIGGERED" if trig else "WAITING", "trigger_time": trig["time"] if trig else tb[-1]["time"], "last_price": last_px, "chg_pct": chg_pct, "prev_chg_pct": pdc, "or_high": orh, "or_low": orl, "entry": ep, "stop": sp, "target": tp, "risk_per_share": rps, "tm_target_pct": round(th / 20, 1), "tm_stop_pct": round(sh / 20, 1), "tm_open_pct": round(oe / 20, 1), "shares_1x": min(int(max_risk // rps), int(capital // ep)), "shares_5x": min(int(max_risk // rps), int((capital * 5) // ep)), "capital": capital, "max_risk": max_risk, "bars": tb, "above_vwap": above_vwap, "ema_bullish": ema_bullish, "rvol": rvol, "rsi14": rsi14, "dma20": dma20, "dma40": dma40, "daily_uptrend": daily_uptrend, "mcap_str": fund["mcap_str"], "roe_str": fund["roe_str"], "rev_growth_str": fund["rev_growth_str"], "pe_str": fund["pe_str"], "sector": fund.get("sector", "NSE Equity"), "hist_win_pct": hist_win_pct, "hist_trades": hist_trades, "score": score}

def scan_continuation(cfg):
    cap, risk = cfg["capital_inr"], cfg["max_risk_inr"]
    universe = discover_nse_universe(cfg)
    with ThreadPoolExecutor(max_workers=24) as ex:
        raw = [r for r in ex.map(lambda t: analyze(t, cap, risk, False), universe) if r]
    matched = [r for r in raw if (not cfg.get("require_prev_day_green", True) or r["prev_chg_pct"] > 0) and (not cfg.get("require_above_vwap", True) or r["above_vwap"]) and (not cfg.get("require_ema_bullish", True) or r["ema_bullish"]) and (not cfg.get("require_daily_uptrend", True) or r["daily_uptrend"]) and (not cfg.get("require_rvol", False) or r["rvol"] >= cfg.get("min_rvol", 1.1)) and r["rsi14"] <= cfg.get("max_rsi", 78.0) and r["chg_pct"] >= 0]
    matched.sort(key=lambda x: x["score"], reverse=True)
    top_n = cfg.get("top_n", 25)
    if len(matched) < top_n:
        seen = {r["ticker"] for r in matched}
        matched.extend(sorted([r for r in raw if r["ticker"] not in seen], key=lambda x: x["score"], reverse=True)[:max(top_n - len(matched), 0)])
    final_list = matched[:top_n]
    seen_final = {r["ticker"] for r in final_list}
    for usym in cfg.get("user_scripts", []):
        if usym not in seen_final:
            ur = analyze(usym, cap, risk, False)
            if ur:
                ur["user_added"] = True
                final_list.append(ur)
        else:
            for r in final_list:
                if r["ticker"] == usym:
                    r["user_added"] = True
    with ThreadPoolExecutor(max_workers=24) as ex:
        funds = list(ex.map(lambda r: fetch_fundamentals(r["ticker"]), final_list))
    for r, f in zip(final_list, funds):
        r.update({k: v for k, v in f.items() if k != "fund_score"})
        r["score"] = round(r["score"] + f["fund_score"], 2)
    final_list.sort(key=lambda x: x["score"], reverse=True)
    return final_list

def build_html(results, primary):
    tpl = open(os.path.join(BASE_DIR, "template.html"), encoding="utf-8").read()
    html = tpl.replace("__DATA_JSON__", json.dumps({r["ticker"]: r for r in results})).replace("__CUR_JSON__", json.dumps(primary))
    open(os.path.join(BASE_DIR, "dashboard.html"), "w", encoding="utf-8").write(html)

def free_port(port=8765):
    try:
        if os.name == "nt":
            for line in subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode().splitlines():
                if "LISTENING" in line: os.system(f"taskkill /F /PID {line.split()[-1]} >nul 2>&1")
        else:
            for pid in subprocess.check_output(["lsof", "-ti", f":{port}"], stderr=subprocess.DEVNULL).decode().split():
                if int(pid) != os.getpid(): os.kill(int(pid), signal.SIGKILL)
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
                        res = fetch_json(f"https://query2.finance.{DOM}/v1/finance/search?q={urllib.parse.quote(q)}&quotesCount=10&newsCount=0").get("quotes", [])
                        for item in res:
                            sym = item.get("symbol", "")
                            if sym.endswith(".NS") and item.get("quoteType") == "EQUITY":
                                out.append({"symbol": sym, "name": item.get("shortname") or item.get("longname") or sym})
                    except Exception: pass
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
                self.wfile.write(json.dumps(out[:7]).encode()); return
            if self.path.startswith("/api/remove/"):
                sym = self.path.split("/api/remove/", 1)[1].strip().upper()
                if not sym.endswith((".NS", ".BO")): sym += ".NS"
                if sym in tickers: tickers.remove(sym)
                if sym in cfg.get("user_scripts", []):
                    cfg["user_scripts"].remove(sym)
                    try:
                        with open(os.path.join(BASE_DIR, "config.json"), "w", encoding="utf-8") as cf:
                            json.dump(cfg, cf, indent=2)
                    except Exception:
                        pass
                try:
                    dh_path = os.path.join(BASE_DIR, "dashboard.html")
                    dh = open(dh_path, encoding="utf-8").read()
                    marker = "const DATA = "
                    if marker in dh:
                        s_idx = dh.index(marker) + len(marker)
                        e_idx = dh.index(";\n", s_idx)
                        cur_map = json.loads(dh[s_idx:e_idx])
                        cur_map.pop(sym, None)
                        dh = dh[:s_idx] + json.dumps(cur_map) + dh[e_idx:]
                        open(dh_path, "w", encoding="utf-8").write(dh)
                except Exception:
                    pass
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
                self.wfile.write(b"{\"ok\":true}"); return
            if self.path.startswith("/api/add/"):
                sym = self.path.split("/api/add/")[1].strip().upper()
                if not sym.endswith((".NS", ".BO")): sym += ".NS"
                if sym not in tickers: tickers.append(sym)
                r = analyze(sym, cap, risk, with_fundamentals=True)
                if r:
                    r["user_added"] = True
                    cfg.setdefault("user_scripts", [])
                    if sym not in cfg["user_scripts"]:
                        cfg["user_scripts"].append(sym)
                        try:
                            with open(os.path.join(BASE_DIR, "config.json"), "w", encoding="utf-8") as cf:
                                json.dump(cfg, cf, indent=2)
                        except Exception:
                            pass
                    try:
                        dh_path = os.path.join(BASE_DIR, "dashboard.html")
                        dh = open(dh_path, encoding="utf-8").read()
                        marker = "const DATA = "
                        if marker in dh:
                            s_idx = dh.index(marker) + len(marker)
                            e_idx = dh.index(";\n", s_idx)
                            cur_map = json.loads(dh[s_idx:e_idx])
                            cur_map[sym] = r
                            dh = dh[:s_idx] + json.dumps(cur_map) + dh[e_idx:]
                            open(dh_path, "w", encoding="utf-8").write(dh)
                    except Exception:
                        pass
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
    print("Stock Pro Desk live at http://127.0.0.1:8765 (Press Ctrl+C to stop)")
    if not os.environ.get("NSE_NO_BROWSER"):
        threading.Timer(0.3, lambda: webbrowser.open("http://127.0.0.1:8765")).start()
    while True: time.sleep(1)

if __name__ == "__main__":
    cfg = load_config()
    results = scan_continuation(cfg)
    build_html(results, results[0]["ticker"])
    start_server([r["ticker"] for r in results], cfg)
