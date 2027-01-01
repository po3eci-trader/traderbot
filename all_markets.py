#!/usr/bin/env python3
"""ALL MARKETS book (owner order 2026-12-24; strategy rebuilt by hunts
2026-12-31, owner: «باید خودت روی استراتژی کار کنی تا بهترین تی پی را بدهد»
+ TP by strategy/hit-probability/performance, not literal words;
13:05 «نباید فارکس حذف بشه اصلی کاری فارکس هست» — forex is the main
work and must never be dropped).
Paper $10,000, risk $100/position (1%), max 10 open, one per symbol.
Three class configs, each walk-forward 60/40, cost 0.06%, ~2y 1H:
- CRYPTO (hunt R1): EMA20 k2.0 fade + RSI7 <=20/>=80, with EMA200
  trend, vol ratio >=1, SL 1.0xATR TP 3.0R. Train exp +0.312R,
  val +0.304R, TP-hit 34.4% vs 25% breakeven.
- FOREX 10 pairs (hunt R1-FX): EMA20 k2.8 fade + RSI4 <=15/>=85, with
  EMA200 trend, vol ratio 0.7-1.5, SL 1.0xATR TP 3.0R. Train n=64
  exp +0.144R, val n=45 exp +0.484R PF 1.63, TP-hit 48.9% vs 25%
  breakeven; forex-realistic cost 0.02% -> +0.423/+0.798R.
- METALS XAU/XAG (hunt R22 2027-01-01, replaces R1-FX RSI7 leg):
  EMA50 k1.5 fade + CMO14 <=-30/>=+30, with EMA200 trend, vol ratio
  0.7-1.5, EU/US hours 07-21 UTC only, SL 2.5xATR TP 2.0R. Train
  n=56 exp +0.282R, val n=42 exp +0.814R PF 3.06, TP-hit 61.9% vs
  33.3% breakeven, 0.144/day (live RSI7 was val +0.758R, 60.0%,
  0.137/day). Robustness: k/thr/geometry/period neighbors all
  both-halves positive, cost 0.12% val +0.771R, XAU+XAG both +.
Old k2.8/RSI4/confirm/SL2/TP1 config was exp -0.114/-0.040R overall
(forex -0.236/-0.120R). News gate unchanged (not backtestable).
Stdlib only."""
import json, os, time, urllib.request, urllib.parse
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "all_markets_state.json")
JOURNAL = os.path.join(HERE, "all_markets_journal.jsonl")

# Hunt R1 2026-12-31 crypto majors; hunt R1-FX same day restored forex
# (owner: forex is the main work, never drop it) + metals, each with its
# own validated config. Untested crypto alts stay out (no data).
CRYPTO = ["BTC","ETH","SOL","XRP","ADA","DOGE","LINK","LTC","AVAX","BNB"]
FOREX = {"EURUSD":"EURUSD=X","GBPUSD":"GBPUSD=X","USDJPY":"USDJPY=X",
         "AUDUSD":"AUDUSD=X","USDCAD":"USDCAD=X","USDCHF":"USDCHF=X",
         "NZDUSD":"NZDUSD=X","EURGBP":"EURGBP=X","EURJPY":"EURJPY=X",
         "GBPJPY":"GBPJPY=X","XAUUSD":"GC=F","XAGUSD":"SI=F"}
METALS = {"XAUUSD","XAGUSD"}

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
    u = f"https://www.okx.com/api/v5/market/candles?instId={sym}-USDT-SWAP&bar=1H&limit=300"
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

def atr_series(rows, n=14):
    """Trailing SMA-of-TR ATR per bar (matches hunt harness)."""
    trs = [0.0]
    for i in range(1, len(rows)):
        h, l, pc = rows[i][2], rows[i][3], rows[i-1][4]
        trs.append(max(h-l, abs(h-pc), abs(l-pc)))
    out = []
    s = 0.0
    for i, tr in enumerate(trs):
        s += tr
        if i > n: s -= trs[i-n]
        out.append(s/min(n, i) if i else 0.0)
    return out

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

def cmo(closes, n=14):
    """Chande Momentum Oscillator, SMA form (matches hunt R22 harness):
    100*(sum gains - sum losses)/(sum gains + sum losses), last n diffs."""
    if len(closes) < n+1: return 0.0
    gains = losses = 0.0
    for i in range(-n, 0):
        d = closes[i] - closes[i-1]
        if d > 0: gains += d
        else: losses -= d
    if gains + losses == 0: return 0.0
    return 100*(gains-losses)/(gains+losses)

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

def signal(rows, sym=None):
    """Class configs from hunts R1 + R1-FX 2026-12-31, on last completed
    bar. All: stretch fade only WITH EMA200 trend (dip-buy in uptrend /
    rally-sell in downtrend). Returns (side, sl_dist, tp_dist, sig_ts).
    - crypto: EMA20 k2.0, RSI7 20/80, vol>=1, SL1ATR TP3R
    - forex:  EMA20 k2.8, RSI4 15/85, vol 0.7-1.5, SL1ATR TP3R
      (val TP-hit 48.9% vs 25% breakeven, exp +0.484R)
    - metals: EMA50 k1.5, CMO14 -30/+30, vol 0.7-1.5, 07-21 UTC,
      SL2.5ATR TP2R (val TP-hit 61.9% vs 33.3% breakeven, exp +0.814R)
    TP chosen by measured hit probability + expectancy (owner 2026-12-31)."""
    if len(rows) < 220: return None
    done = rows[:-1]  # last completed
    closes = [r[4] for r in done]
    price = closes[-1]
    e200 = ema(closes, 200)
    atrs = atr_series(done); a = atrs[-1]
    if a <= 0: return None
    vol_ratio = a / (sum(atrs[-200:]) / len(atrs[-200:]))
    if sym in METALS:
        hour = (done[-1][0]//3600) % 24
        if hour < 7 or hour > 21: return None
        if not (0.7 <= vol_ratio < 1.5): return None
        base = ema(closes, 50); k = 1.5
        r = cmo(closes, 14); lo, hi = -30, 30
        sl_dist = 2.5*a; tp_dist = 2.0*sl_dist
    elif sym in FOREX:
        if not (0.7 <= vol_ratio < 1.5): return None
        base = ema(closes, 20); k = 2.8
        r = rsi(closes, 4); lo, hi = 15, 85
        sl_dist = 1.0*a; tp_dist = 3.0*sl_dist
    else:
        if vol_ratio < 1.0: return None
        base = ema(closes, 20); k = 2.0
        r = rsi(closes, 7); lo, hi = 20, 80
        sl_dist = 1.0*a; tp_dist = 3.0*sl_dist
    if price <= base - k*a and r <= lo and price > e200:
        return ("LONG", sl_dist, tp_dist, done[-1][0])
    if price >= base + k*a and r >= hi and price < e200:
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
        sig = signal(rows, sym)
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
