#!/usr/bin/env python3
"""PUMP-SHORT book (owner 2026-12-24): short pumped coins ONLY with special
conditions. Backtest OKX 1H 1y 10 majors: pump>=8%/24h + RSI14>=70 +
stretch>=3 ATR above EMA20 + rejection candle (close<open), TP 1.5R,
SL 2 ATR, max hold 72h -> 44t WR 61.4% PF 2.28 net +22.18R, both halves +.
Paper $10,000, risk $100/pos, max 5 open. News gate: no short if headline
sentiment strongly positive. Signals to second Telegram bot."""
import json, os, time, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
STATE=os.path.join(HERE,"pump_short_state.json")
JOURNAL=os.path.join(HERE,"pump_short_journal.jsonl")
CRYPTO=["BTC","ETH","SOL","XRP","ADA","DOGE","LINK","LTC","AVAX","BNB",
        "DOT","ATOM","NEAR","UNI","ARB","OP","INJ","SUI","APT","FIL"]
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
def fetch(url,timeout=6):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
    return urllib.request.urlopen(req,timeout=timeout).read().decode("utf-8","ignore")
def okx_1h(sym):
    u=f"https://www.okx.com/api/v5/market/candles?instId={sym}-USDT-SWAP&bar=1H&limit=120"
    d=json.loads(fetch(u))
    return sorted((int(r[0])//1000,float(r[1]),float(r[2]),float(r[3]),float(r[4])) for r in d["data"])
def ema(vals,n):
    k=2/(n+1); e=vals[0]
    for v in vals[1:]: e=v*k+e*(1-k)
    return e
def atr(rows,n=14):
    a=0.0
    for i in range(1,len(rows)):
        tr=max(rows[i][2]-rows[i][3],abs(rows[i][2]-rows[i-1][4]),abs(rows[i][3]-rows[i-1][4]))
        a=tr if i==1 else (a*(n-1)+tr)/n
    return a
def rsi(closes,n=14):
    g=l=0.0
    for i in range(1,len(closes)):
        d=closes[i]-closes[i-1]
        if i<=n: g+=max(d,0)/n; l+=max(-d,0)/n
        else: g=(g*(n-1)+max(d,0))/n; l=(l*(n-1)+max(-d,0))/n
    return 100.0 if l==0 else 100-100/(1+g/l)
ALIASES={"BTC":["bitcoin"],"ETH":["ethereum"],"SOL":["solana"],"XRP":["xrp","ripple"],
 "ADA":["cardano"],"DOGE":["dogecoin"],"LINK":["chainlink"],"LTC":["litecoin"],"AVAX":["avalanche"]}
POS=["etf inflow","inflows","approval","approved","partnership","launch","surge","rally",
 "record high","adoption","upgrade","bullish","breakout","all-time high"]
NEG=["hack","exploit","lawsuit","charges","ban ","outflow","crash","plunge","liquidation",
 "fraud","investigation","rejection","rejected","bearish","unlock","sell-off","selloff"]
def news_scores(state,now_ts):
    cache=state.get("news_cache") or {}
    if cache.get("ts") and now_ts-cache["ts"]<1800: return cache.get("scores",{})
    scores={}
    try:
        import re; titles=[]
        for url in ("https://www.coindesk.com/arc/outboundfeeds/rss/",
                    "https://cointelegraph.com/rss","https://decrypt.co/feed"):
            try:
                raw=fetch(url,6)
                titles+=[t.lower() for t in re.findall(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>",raw,re.S)]
            except Exception: continue
        for sym,al in ALIASES.items():
            sc=sum((sum(1 for w in POS if w in t)-sum(1 for w in NEG if w in t))
                   for t in titles if any(a in t for a in al))
            if sc: scores[sym]=sc
        state["news_cache"]={"ts":now_ts,"scores":scores}
    except Exception: return {}
    return scores
def load():
    if os.path.exists(STATE): return json.load(open(STATE))
    return {"equity":10000.0,"positions":[],"opened":0,"closed":0,"wins":0,"seen":{},"news_cache":{}}
def journal(ev):
    with open(JOURNAL,"a") as f: f.write(json.dumps(ev)+"\n")
def send_bot2(text):
    tok=os.environ.get("TELEGRAM_BOT_TOKEN2"); chat=os.environ.get("TELEGRAM_CHAT_ID")
    if not tok or not chat: return
    try:
        req=urllib.request.Request(f"https://api.telegram.org/bot{tok}/sendMessage",
            data=json.dumps({"chat_id":int(chat),"text":text}).encode(),
            headers={"Content-Type":"application/json"})
        urllib.request.urlopen(req,timeout=15).read()
    except Exception: pass
def main():
    now_ts=int(time.time()); st=load(); news=news_scores(st,now_ts)
    prices={}; series={}
    # CADENCE FIX 2026-12-27: parallel fetch (was 20 sequential), order kept
    from concurrent.futures import ThreadPoolExecutor
    def _one(sym):
        try: return sym, okx_1h(sym), None
        except Exception as e: return sym, None, e
    with ThreadPoolExecutor(max_workers=8) as ex:
        for sym, rows, err in ex.map(_one, CRYPTO):
            if err is not None: print(sym,"data error",err)
            else: series[sym]=rows; prices[sym]=rows[-1][4]
    still=[]
    for p in st["positions"]:
        pr=prices.get(p["symbol"])
        if pr is None: still.append(p); continue
        hit=None
        if pr>=p["sl"]: hit=("SL",p["sl"])
        elif pr<=p["tp"]: hit=("TP",p["tp"])
        elif now_ts-p["opened_at"]>72*3600: hit=("TIME",pr)
        if hit:
            pnl=(p["entry"]-hit[1])/p["entry"]*p["notional"]
            st["equity"]+=pnl; st["closed"]+=1
            if pnl>0: st["wins"]+=1
            journal({"event":"close","ts":now_ts,"symbol":p["symbol"],"side":"SHORT",
                     "entry":p["entry"],"exit":hit[1],"reason":hit[0],"pnl":round(pnl,2)})
            print(f"CLOSE {p['symbol']} SHORT {hit[0]} pnl ${pnl:.2f}")
            if hit[0]=="TP":  # owner 2026-12-26: report TP hit + price
                send_bot2(f"✅ {p['symbol']} SHORT TP HIT (Pump-Short)\nEntry: {fmt_price(p['entry'], p['symbol'])}\nTP hit at: {fmt_price(hit[1], p['symbol'])}")
        else: still.append(p)
    st["positions"]=still
    open_syms={p["symbol"] for p in st["positions"]}
    for sym,rows in series.items():
        if len(st["positions"])>=5 or sym in open_syms or len(rows)<60: continue
        done=rows[:-1]; closes=[r[4] for r in done]
        gain=(closes[-1]/closes[-25]-1)*100
        a=atr(done); stretch=(closes[-1]-ema(closes,20))/a if a else 0
        r=rsi(closes); confirm=closes[-1]<done[-1][1]
        if not (gain>=8 and r>=70 and stretch>=3 and confirm): continue
        sig_ts=done[-1][0]
        if st["seen"].get(sym)==sig_ts: continue
        st["seen"][sym]=sig_ts
        ns=news.get(sym,0)
        if ns>=3:
            print(f"NEWS GATE skip {sym} SHORT score {ns}"); continue
        price=prices[sym]; sl=price+2*a; tp=price-3.0*(sl-price)  # owner: profit >=3x loss
        sl_pct=(sl-price)/price
        if sl_pct<0.001 or sl_pct>0.15: continue
        notional=100.0/sl_pct
        st["positions"].append({"symbol":sym,"side":"SHORT","entry":price,"sl":sl,"tp":tp,
            "notional":round(notional,2),"opened_at":now_ts,"gain24":round(gain,1),
            "rsi":round(r,1),"news":ns})
        st["opened"]+=1
        journal({"event":"open","ts":now_ts,"symbol":sym,"side":"SHORT","entry":price,
                 "sl":sl,"tp":tp,"gain24":round(gain,1),"rsi":round(r,1),"news":ns})
        print(f"OPEN {sym} SHORT @ {fmt_price(price, sym)} SL {fmt_price(sl, sym)} TP {fmt_price(tp, sym)} pump24 {gain:.1f}% RSI {r:.0f}")
        send_bot2(f"🔴 {sym} SHORT (Pump-Short)\nEntry: {fmt_price(price, sym)}\nTP: {fmt_price(tp, sym)}\nSL: {fmt_price(sl, sym)}\nPump 24h: +{gain:.1f}% RSI: {r:.0f}")
    json.dump(st,open(STATE,"w"),indent=1)
    print(f"PUMP-SHORT equity ${st['equity']:.2f} open {len(st['positions'])} "
          f"opened {st['opened']} closed {st['closed']} wins {st['wins']}")
if __name__=="__main__": main()
