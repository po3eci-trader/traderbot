#!/usr/bin/env python3
"""ALL MARKETS book (owner order 2026-12-24): same 97%-style strategy + news
on ALL forex + crypto majors. Paper $10,000, risk $100/position (1%),
max 10 open, one per symbol. Strategy (strict k2.8, owner geometry
2026-12-24): Keltner fade (EMA20, k2.8 stretch) on 1H completed bars +
RSI(4) extreme (<=15/>=85) + reversal-confirmation candle, SL 2xATR,
TP 1.0x SL distance (forex TP floor 10 pips; geometry by measured
TP-hit probability/expectancy, owner 2026-12-31 — see below), news gate (extreme headline
sentiment blocks opposite side). Stdlib only."""
import json, os, time, urllib.request, urllib.parse
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "all_markets_state.json")
JOURNAL = os.path.join(HERE, "all_markets_journal.jsonl")

CRYPTO = ["BTC","ETH","SOL","XRP","ADA","DOGE","LINK","LTC","AVAX","BNB",
          "DOT","ATOM","NEAR","UNI","ARB","OP","INJ","SUI","APT","FIL"]
FOREX = {"EURUSD":"EURUSD=X","GBPUSD":"GBPUSD=X","USDJPY":"USDJPY=X",
         "AUDUSD":"AUDUSD=X","USDCAD":"USDCAD=X","USDCHF":"USDCHF=X",
         "NZDUSD":"NZDUSD=X","EURGBP":"EURGBP=X","EURJPY":"EURJPY=X",
         "GBPJPY":"GBPJPY=X","XAUUSD":"GC=F","XAGUSD":"SI=F"}

FOREX5 = {"EURUSD","GBPUSD","AUDUSD","USDCAD","USDCHF","NZDUSD","EURGBP"}
def fmt_price(x, sym=None):
    """Magnitude/symbol-aware price format for Telegram. Never scientific
    notation (bug 2026-12-31: BTC showed as 5.093e+04, EURJPY as 172.5)."""
    if x is None:
        return "-"
    if sym and sym.endswith("JPY"):
        return f"{x:,.3f}"
    if sym in FOREX5:
        return f"{x:.5f}"
    ax = abs(x)
    if ax >= 1000:
        s = f"{x:,.2f}"
    elif ax >= 100:
        s = f"{x:,.2f}"
    elif ax >= 1:
        s = f"{x:.4f}"
    elif ax >= 0.01:
        s = f"{x:.5f}"
    else:
        s = f"{x:.8f}"
    return s.rstrip("0").rstrip(".") if "." in s else s

def fetch(url, timeout=6):
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8","ignore")

def okx_1h(sym):
    u = f"https://www.okx.com/api/v5/market/candles?instId={sym}-USDT-SWAP&bar=1H&limit=120"
    d = json.loads(fetch(u))
    rows = [(int(r[0])//1000, float(r[1]), float(r[2]), float(r[3]), float(r[4]))
            for r in d["data"]]
    return sorted(rows)

def yahoo_1h(ticker):
    u = ("https://query1.finance.yahoo.com/v8/finance/chart/"
         + urllib.parse.quote(ticker) + "?interval=60m&range=30d")
    d = json.loads(fetch(u))
    r = d["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    rows = []
    for i, ts in enumerate(r["timestamp"]):
        if q["close"][i] is None: continue
        rows.append((ts, q["open"][i], q["high"][i], q["low"][i], q["close"][i]))
    return rows

def ema(vals, n):
    k = 2/(n+1); e = vals[0]
    for v in vals[1:]: e = v*k + e*(1-k)
    return e

def atr(rows, n=14):
    trs = []
    for i in range(1, len(rows)):
        h, l, pc = rows[i][2], rows[i][3], rows[i-1][4]
        trs.append(max(h-l, abs(h-pc), abs(l-pc)))
    return sum(trs[-n:])/min(n, len(trs))

def rsi(closes, n=4):
    if len(closes) < n+1: return 50.0
    gains = losses = 0.0
    for i in range(-n, 0):
        d = closes[i] - closes[i-1]
        if d > 0: gains += d
        else: losses -= d
    if losses == 0: return 100.0
    rs = (gains/n) / (losses/n)
    return 100 - 100/(1+rs)

# news layer (same as bot_trader v193)
ALIASES = {"BTC":["bitcoin"],"ETH":["ethereum"],"SOL":["solana"],"XRP":["xrp","ripple"],
 "ADA":["cardano"],"DOGE":["dogecoin"],"LINK":["chainlink"],"LTC":["litecoin"],
 "AVAX":["avalanche"],"BNB":["bnb"],"XAUUSD":["gold"],"XAGUSD":["silver"],
 "EURUSD":["euro"],"GBPUSD":["pound","sterling"],"USDJPY":["yen"],"AUDUSD":["aussie"]}
POS = ["etf inflow","inflows","approval","approved","partnership","launch","surge","rally",
 "record high","adoption","upgrade","bullish","breakout","all-time high"]
NEG = ["hack","exploit","lawsuit","charges","ban ","outflow","crash","plunge","liquidation",
 "fraud","investigation","rejection","rejected","bearish","unlock","sell-off","selloff"]
def news_scores(state, now_ts):
    cache = state.get("news_cache") or {}
    if cache.get("ts") and now_ts - cache["ts"] < 1800:
        return cache.get("scores", {})
    scores = {}
    try:
        import re
        titles = []
        for url in ("https://www.coindesk.com/arc/outboundfeeds/rss/",
                    "https://cointelegraph.com/rss", "https://decrypt.co/feed"):
            try:
                raw = fetch(url, 6)
                titles += [t.lower() for t in re.findall(
                    r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", raw, re.S)]
            except Exception: continue
        for sym, al in ALIASES.items():
            sc = 0
            for t in titles:
                if any(a in t for a in al):
                    sc += sum(1 for w in POS if w in t) - sum(1 for w in NEG if w in t)
            if sc: scores[sym] = sc
        state["news_cache"] = {"ts": now_ts, "scores": scores}
    except Exception:
        return {}
    return scores

def load():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"equity":10000.0,"positions":[],"opened":0,"closed":0,"wins":0,"seen":{},"news_cache":{}}

def journal(ev):
    with open(JOURNAL,"a") as f: f.write(json.dumps(ev)+"\n")

def signal(rows):
    """Keltner fade + RSI extreme on last completed bar. Returns (side, sl_dist, tp_dist, sig_ts)."""
    if len(rows) < 40: return None
    done = rows[:-1]  # last completed
    closes = [r[4] for r in done]
    price = closes[-1]; e = ema(closes, 20); a = atr(done)
    if a <= 0: return None
    upper, lower = e + 2.8*a, e - 2.8*a
    r = rsi(closes, 4)
    sl_dist = 2.0*a; tp_dist = 1.0*sl_dist
    # Geometry by performance, not literal ratio (owner 2026-12-31: TP must
    # follow strategy + TP-hit probability). Grid 2026-12-31, 21 symbols ~2y
    # 1H, walk-forward 60/40, cost 0.06%: old TP3R val exp -0.139R/trade,
    # TP-hit 23.0% vs 25% breakeven; TP1R val exp -0.040R, TP-hit 53.9% vs
    # 50% breakeven (train -0.113R vs -0.135R). No geometry was positive in
    # both halves at taker cost; TP1R is the best validated expectancy.
    if price <= lower and r <= 15 and closes[-1] > done[-1][1]:
        return ("LONG", sl_dist, tp_dist, done[-1][0])
    if price >= upper and r >= 85 and closes[-1] < done[-1][1]:
        return ("SHORT", sl_dist, tp_dist, done[-1][0])
    return None

def main():
    now_ts = int(time.time())
    st = load(); news = news_scores(st, now_ts)
    prices = {}; series = {}
    # CADENCE FIX 2026-12-27: parallel fetch (was 32 sequential), order kept
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(s, okx_1h, s) for s in CRYPTO] + [(s, yahoo_1h, t) for s, t in FOREX.items()]
    def _one(job):
        sym, fn, arg = job
        try: return sym, fn(arg), None
        except Exception as e: return sym, None, e
    with ThreadPoolExecutor(max_workers=8) as ex:
        for sym, rows, err in ex.map(_one, jobs):
            if err is not None: print(sym, "data error", err)
            else: series[sym] = rows; prices[sym] = rows[-1][4]
    # manage closes
    still = []
    for p in st["positions"]:
        pr = prices.get(p["symbol"])
        if pr is None: still.append(p); continue
        hit = None
        if p["side"]=="LONG":
            if pr <= p["sl"]: hit = ("SL", p["sl"])
            elif pr >= p["tp"]: hit = ("TP", p["tp"])
        else:
            if pr >= p["sl"]: hit = ("SL", p["sl"])
            elif pr <= p["tp"]: hit = ("TP", p["tp"])
        if hit:
            move = (hit[1]-p["entry"])/p["entry"] if p["side"]=="LONG" else (p["entry"]-hit[1])/p["entry"]
            pnl = move * p["notional"]
            st["equity"] += pnl; st["closed"] += 1
            if pnl > 0: st["wins"] += 1
            journal({"event":"close","ts":now_ts,"symbol":p["symbol"],"side":p["side"],
                     "entry":p["entry"],"exit":hit[1],"reason":hit[0],"pnl":round(pnl,2)})
            print(f"CLOSE {p['symbol']} {p['side']} {hit[0]} pnl ${pnl:.2f}")
            if hit[0] == "TP":  # owner 2026-12-26: report TP hit + price
                tok2 = os.environ.get("TELEGRAM_BOT_TOKEN2"); chat = os.environ.get("TELEGRAM_CHAT_ID")
                if tok2 and chat:
                    try:
                        txt = (f"✅ {p['symbol']} {p['side']} TP HIT (All Markets)\n"
                               f"Entry: {fmt_price(p['entry'], p['symbol'])}\nTP hit at: {fmt_price(hit[1], p['symbol'])}")
                        req = urllib.request.Request(
                            f"https://api.telegram.org/bot{tok2}/sendMessage",
                            data=json.dumps({"chat_id": int(chat), "text": txt}).encode(),
                            headers={"Content-Type":"application/json"})
                        urllib.request.urlopen(req, timeout=15).read()
                    except Exception: pass
        else: still.append(p)
    st["positions"] = still
    open_syms = {p["symbol"] for p in st["positions"]}
    for sym, rows in series.items():
        if len(st["positions"]) >= 10 or sym in open_syms: continue
        sig = signal(rows)
        if not sig: continue
        side, sl_dist, tp_dist, sig_ts = sig
        if st["seen"].get(sym) == sig_ts: continue
        st["seen"][sym] = sig_ts
        ns = news.get(sym, 0)
        if (side=="LONG" and ns <= -3) or (side=="SHORT" and ns >= 3):
            print(f"NEWS GATE skip {sym} {side} score {ns}"); continue
        price = prices[sym]
        sl_pct = sl_dist/price
        if sl_pct < 0.001 or sl_pct > 0.08: continue
        risk = 100.0; notional = risk/sl_pct
        sl = price-sl_dist if side=="LONG" else price+sl_dist
        pip = 0.01 if sym.endswith("JPY") else 0.0001
        if sym in ("EURUSD","GBPUSD","USDJPY","AUDUSD","USDCAD","USDCHF","NZDUSD","EURGBP","EURJPY","GBPJPY"):
            tp_dist = max(tp_dist, 10*pip)  # owner: min 10 pip target
        tp = price+tp_dist if side=="LONG" else price-tp_dist
        st["positions"].append({"symbol":sym,"side":side,"entry":price,"sl":sl,"tp":tp,
                                "notional":round(notional,2),"opened_at":now_ts,"news":ns})
        st["opened"] += 1
        journal({"event":"open","ts":now_ts,"symbol":sym,"side":side,"entry":price,
                 "sl":sl,"tp":tp,"news":ns})
        print(f"OPEN {sym} {side} @ {fmt_price(price, sym)} SL {fmt_price(sl, sym)} TP {fmt_price(tp, sym)} news {ns}")
        tok2 = os.environ.get("TELEGRAM_BOT_TOKEN2")
        chat = os.environ.get("TELEGRAM_CHAT_ID")
        if tok2 and chat:
            try:
                txt = (f"{'🟢' if side=='LONG' else '🔴'} {sym} {side} (All Markets)\n"
                       f"Entry: {fmt_price(price, sym)}\nTP: {fmt_price(tp, sym)}\nSL: {fmt_price(sl, sym)}")
                req = urllib.request.Request(
                    f"https://api.telegram.org/bot{tok2}/sendMessage",
                    data=json.dumps({"chat_id": int(chat), "text": txt}).encode(),
                    headers={"Content-Type":"application/json"})
                urllib.request.urlopen(req, timeout=15).read()
            except Exception: pass
    json.dump(st, open(STATE,"w"), indent=1)
    print(f"ALL-MARKETS equity ${st['equity']:.2f} open {len(st['positions'])} "
          f"opened {st['opened']} closed {st['closed']} wins {st['wins']} "
          f"symbols {len(series)} news {news}")

if __name__ == "__main__": main()
