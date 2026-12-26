"""GEO separate strategy book (owner orders 2026-12-22 03:28 + 03:29 Asia/Kabul):
«این رو جدا تست کن این رو یک استراتژی جداگانه درست کن» +
«این بات باید بیشتر سیگنال فارکس بدهد نه کریپتو».
Geometry strategy: TP distance > SL distance always, avgWin > avgLoss design.
FOREX-MAJORITY by design: 8 forex/metal legs vs 4 crypto legs (~80% of
expected signals forex). Separate paper book $10,000, risk $100/position (1%).
Opens ONLY on actual live signals (last completed bar), dedupe tag+sig_ts,
manages TP/SL/TIME/trailing/breakeven. Never touches bot_trader.py /
state_trader.json / basket100 files; refuses to run while bot_trader.py alive.
Needs a 10-min scheduled cycle (parent schedules; not created here).
Forex legs passed geometry bars at 0.02% cost unless noted; crypto legs from
geometry_flip 8-leg stack (top 4 kept). EURUSD/EURGBP geometry legs pass only
at <=0.01% cost -> shadow-only list in state, NOT traded."""
import json, os, math, time, bisect, subprocess, urllib.request, urllib.parse
from datetime import datetime, timezone
HERE=os.path.dirname(os.path.abspath(__file__))
STATE=os.path.join(HERE,"geo_state.json")
UA={"User-Agent":"Mozilla/5.0"}
RISK_USD=100.0; START_EQUITY=10000.0
COST={"forex":0.01,"crypto":0.06}  # % round trip for PnL accounting

LEGS=[
 # forex / metals (Yahoo 1H) — geometry passers at 0.02% cost
 {"tag":"geo_xau_donch20","kind":"forex","sym":"XAU","yahoo":"GC=F","fam":"donch20","sess":"dual","sl":2.0,"tp":2.0,"comp":"plain","tf":"1H"},
 {"tag":"geo_xau_donch40ldn","kind":"forex","sym":"XAU","yahoo":"GC=F","fam":"donch40","sess":"ldn","sl":1.5,"tp":2.0,"comp":"plain","tf":"1H"},
 {"tag":"geo_xag_bb_ny","kind":"forex","sym":"XAG","yahoo":"SI=F","fam":"bb18/1.75","sess":"ny","sl":2.5,"tp":2.0,"comp":"plain","tf":"1H"},
 {"tag":"geo_xag_donch40_trail","kind":"forex","sym":"XAG","yahoo":"SI=F","fam":"donch40","sess":"ny","sl":1.5,"tp":2.0,"comp":"trail0.3","tf":"1H"},
 {"tag":"geo_aud_rsirev5","kind":"forex","sym":"AUDUSD","yahoo":"AUDUSD=X","fam":"rsirev5","sess":"dual","sl":1.5,"tp":1.25,"comp":"plain","tf":"1H"},
 {"tag":"geo_cad_donch20ldn","kind":"forex","sym":"USDCAD","yahoo":"USDCAD=X","fam":"donch20","sess":"ldn","sl":3.0,"tp":1.25,"comp":"plain","tf":"1H"},
 {"tag":"geo_chf_donch40","kind":"forex","sym":"USDCHF","yahoo":"USDCHF=X","fam":"donch40","sess":"dual","sl":3.5,"tp":1.25,"comp":"plain","tf":"1H"},
 {"tag":"geo_nzd_bb_ldn","kind":"forex","sym":"NZDUSD","yahoo":"NZDUSD=X","fam":"bb18/1.75","sess":"ldn","sl":1.5,"tp":1.25,"comp":"plain","tf":"1H"},
 # crypto (OKX) — geometry_flip stack top legs
 {"tag":"geo_sol_bb","kind":"crypto","sym":"SOL","fam":"bb18/1.75","sess":"dual","sl":3.0,"tp":1.5,"comp":"plain","tf":"1H"},
 {"tag":"geo_sol_kelt30","kind":"crypto","sym":"SOL","fam":"kelt2.0","sess":"ny","sl":3.5,"tp":1.25,"comp":"plain","tf":"30m"},
 {"tag":"geo_avax_bb_trail","kind":"crypto","sym":"AVAX","fam":"bb18/1.75","sess":"dual","sl":1.5,"tp":1.5,"comp":"trail0.3","tf":"1H"},
 {"tag":"geo_eth_rsirev4","kind":"crypto","sym":"ETH","fam":"rsirev4","sess":"all","sl":2.0,"tp":1.5,"comp":"plain","tf":"1H"},
]
SHADOW_ONLY=[  # pass only at <=0.01% cost, not traded
 "EURUSD bb18/1.75 1H ldn sl3.5 tp1.5 (0.01% pass, 0.02% fail)",
 "EURGBP bb18/1.75 1H ny sl2.0 tp1.25 (0.01% pass, 0.02% fail)",
 "USDJPY kelt2.0 1H ny sl1.5 tp1.25 (0.005% only, thin n=30)",
 "GBPUSD: no geometry passer at any tested cost",
 "GBPJPY: no geometry passer at any tested cost",
]
SESSIONS={"all":lambda h:True,"ldn":lambda h:7<=h<11,"ny":lambda h:13<=h<21,
          "dual":lambda h:(7<=h<11) or (13<=h<21)}

def bot_running():
    out=subprocess.run(["ps","-eo","pid=,comm=,args="],capture_output=True,text=True).stdout
    me=str(os.getpid())
    for line in out.splitlines():
        p=line.split(None,2)
        if len(p)==3 and p[1].startswith("python") and "bot_trader.py" in p[2] and p[0]!=me:
            return True
    return False

def ema(v,n):
    k=2/(n+1); out=[None]*len(v); s=None
    for i,x in enumerate(v):
        s=x if s is None else x*k+s*(1-k)
        if i>=n-1: out[i]=s
    return out
def atr(rows,n=14):
    out=[0.0]*len(rows); s=None
    for i in range(1,len(rows)):
        h,l,pc=rows[i][2],rows[i][3],rows[i-1][4]
        tr=max(h-l,abs(h-pc),abs(l-pc)); s=tr if s is None else (s*(n-1)+tr)/n
        out[i]=s
    return out
def rsi(v,n):
    out=[50.0]*len(v); g=l=None
    for i in range(1,len(v)):
        d=v[i]-v[i-1]; up,dn=max(d,0),max(-d,0)
        if g is None: g,l=up,dn
        else: g=(g*(n-1)+up)/n; l=(l*(n-1)+dn)/n
        if i>=n: out[i]=100.0 if l==0 else 100-100/(1+g/l)
    return out
def sma_sd(v,n):
    om=[None]*len(v); osd=[None]*len(v); s=ss=0.0
    for i,x in enumerate(v):
        s+=x; ss+=x*x
        if i>=n: s-=v[i-n]; ss-=v[i-n]**2
        if i>=n-1:
            m=s/n; om[i]=m; osd[i]=math.sqrt(max(ss/n-m*m,0))
    return om,osd

def leg_signals(rows,fam):
    c=[r[4] for r in rows]; h=[r[2] for r in rows]; l=[r[3] for r in rows]
    e20,e200,a=ema(c,20),ema(c,200),atr(rows); sig=[]
    if fam.startswith("donch"):
        n=int(fam[5:])
        for i in range(210,len(rows)):
            if c[i]>max(h[i-n:i]): sig.append((i,1))
            elif c[i]<min(l[i-n:i]): sig.append((i,-1))
    elif fam.startswith("bb"):
        n,k=18,1.75; m,sd=sma_sd(c,n)
        for i in range(210,len(rows)):
            if None in (m[i],m[i-1],sd[i],sd[i-1],e200[i]): continue
            up,dn=m[i]+k*sd[i],m[i]-k*sd[i]; pup,pdn=m[i-1]+k*sd[i-1],m[i-1]-k*sd[i-1]
            if c[i-1]<pdn and c[i]>=dn and c[i]>e200[i]: sig.append((i,1))
            elif c[i-1]>pup and c[i]<=up and c[i]<e200[i]: sig.append((i,-1))
    elif fam.startswith("kelt"):
        k=2.0
        for i in range(210,len(rows)):
            if None in (e20[i],e20[i-1],e200[i]) or a[i]<=0 or a[i-1]<=0: continue
            up,dn=e20[i]+k*a[i],e20[i]-k*a[i]; pup,pdn=e20[i-1]+k*a[i-1],e20[i-1]-k*a[i-1]
            if c[i-1]<pdn and c[i]>=dn and c[i]>e200[i]: sig.append((i,1))
            elif c[i-1]>pup and c[i]<=up and c[i]<e200[i]: sig.append((i,-1))
    elif fam.startswith("rsirev"):
        p=int(fam[6:]); lo,hi=(10,90) if p==4 else (15,85); r=rsi(c,p)
        for i in range(210,len(rows)):
            if e200[i] is None: continue
            if r[i-1]<lo and r[i]>=lo and c[i]>e200[i]: sig.append((i,1))
            elif r[i-1]>hi and r[i]<=hi and c[i]<e200[i]: sig.append((i,-1))
    return sig,a

def fetch_yahoo(sym):
    url="https://query1.finance.yahoo.com/v8/finance/chart/"+urllib.parse.quote(sym)+"?range=60d&interval=60m"
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=8) as r: j=json.loads(r.read().decode())
    res=j["chart"]["result"][0]; ts=res["timestamp"]; q=res["indicators"]["quote"][0]; rows=[]
    for i,t in enumerate(ts):
        o,h,l,c=q["open"][i],q["high"][i],q["low"][i],q["close"][i]
        if None in (o,h,l,c): continue
        rows.append([int(t),float(o),float(h),float(l),float(c),0.0])
    rows.sort(); return rows

def fetch_okx(sym,bar):
    inst=f"{sym}-USDT-SWAP"
    url=f"https://www.okx.com/api/v5/market/history-candles?instId={inst}&bar={bar}&limit=300"
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=8) as r: d=json.loads(r.read().decode())
    rows=[[int(x[0])//1000,float(x[1]),float(x[2]),float(x[3]),float(x[4]),float(x[5])]
          for x in reversed(d.get("data",[]))]
    rows.sort(); return rows

def last_price(leg,rows):
    if leg["kind"]=="crypto":
        try:
            inst=f"{leg['sym']}-USDT-SWAP"
            req=urllib.request.Request(f"https://www.okx.com/api/v5/market/ticker?instId={inst}",headers=UA)
            with urllib.request.urlopen(req,timeout=6) as r: d=json.loads(r.read().decode())
            return float(d["data"][0]["last"])
        except Exception: pass
    return rows[-1][4] if rows else None

def load_state():
    if os.path.exists(STATE): return json.load(open(STATE))
    return {"created_ts":int(time.time()),"equity_start":START_EQUITY,"equity":START_EQUITY,
            "risk_usd":RISK_USD,"legs":[l["tag"] for l in LEGS],"shadow_only":SHADOW_ONLY,
            "opened_total":0,"seen":[],"open":[],"closed":[]}

def main():
    if bot_running():
        print("SKIP: bot_trader.py running"); return
    st=load_state(); now=int(time.time()); seen=set(st["seen"])
    # fetch series once per (kind,sym,tf)
    series={}
    # CADENCE FIX 2026-12-27: parallel fetch (was 10 sequential, 30s timeouts)
    from concurrent.futures import ThreadPoolExecutor
    _keys={}
    for leg in LEGS:
        _keys.setdefault((leg["kind"],leg["sym"],leg["tf"]), leg)
    def _one(item):
        key, leg = item
        try:
            return key, (fetch_yahoo(leg["yahoo"]) if leg["kind"]=="forex"
                         else fetch_okx(leg["sym"],leg["tf"])), None
        except Exception as e:
            return key, [], e
    with ThreadPoolExecutor(max_workers=8) as ex:
        for key, rows, err in ex.map(_one, list(_keys.items())):
            if err is not None: print(f"fetch error {key}: {err}")
            series[key]=rows
    opened,closed=[],[]
    # manage closes
    still=[]
    for pos in st["open"]:
        leg=next(l for l in LEGS if l["tag"]==pos["tag"])
        rows=series.get((leg["kind"],leg["sym"],leg["tf"]),[])
        px=last_price(leg,rows); reason=None; exit_px=None
        side=1 if pos["side"]=="LONG" else -1
        if px is not None:
            fav=side*(px-pos["entry"])
            if pos.get("be_r") and not pos.get("be_armed") and fav>=pos["be_r"]*pos["sl_dist"]:
                pos["be_armed"]=True
                pos["sl"]=max(pos["sl"],pos["entry"]) if side==1 else min(pos["sl"],pos["entry"])
            if pos.get("trail_r"):
                pos["peak"]=max(pos.get("peak",pos["entry"]),px) if side==1 else min(pos.get("peak",pos["entry"]),px)
                tstop=pos["peak"]-side*pos["trail_r"]*pos["sl_dist"]
                pos["sl"]=max(pos["sl"],tstop) if side==1 else min(pos["sl"],tstop)
            if (side==1 and px<=pos["sl"]) or (side==-1 and px>=pos["sl"]):
                reason,exit_px="SL",pos["sl"]
            elif (side==1 and px>=pos["tp"]) or (side==-1 and px<=pos["tp"]):
                reason,exit_px="TP",pos["tp"]
            elif now-pos["opened_ts"]>=pos["max_hold_sec"]:
                reason,exit_px="TIME",px
        if reason:
            ret_pct=side*(exit_px-pos["entry"])/pos["entry"]*100-COST[leg["kind"]]
            r=ret_pct/(pos["sl_dist"]/pos["entry"]*100)
            pos.update({"closed_ts":now,"exit":exit_px,"reason":reason,"r":round(r,4),"pnl_usd":round(r*RISK_USD,2)})
            st["equity"]=round(st["equity"]+r*RISK_USD,2); st["closed"].append(pos); closed.append(pos)
        else:
            still.append(pos)
    st["open"]=still
    # open on fresh signals (last completed bar, within 3h)
    for leg in LEGS:
        rows=series.get((leg["kind"],leg["sym"],leg["tf"]),[])
        if len(rows)<220: continue
        bar_s=3600 if leg["tf"]=="1H" else 1800
        completed=[r for r in rows if r[0]+bar_s<=now]
        if len(completed)<220: continue
        sig,a=leg_signals(completed,leg["fam"])
        if not sig: continue
        idx,side=sig[-1]
        if idx!=len(completed)-1: continue  # only freshest completed bar
        sig_ts=completed[idx][0]
        if now-sig_ts>3*3600: continue
        if datetime.fromtimestamp(sig_ts,timezone.utc).weekday()>=5 and leg["kind"]=="forex": continue
        if not SESSIONS[leg["sess"]](datetime.fromtimestamp(sig_ts,timezone.utc).hour): continue
        key=f"{leg['tag']}|{sig_ts}"
        if key in seen: continue
        seen.add(key)
        entry=completed[idx][4]; sld=leg["sl"]*a[idx]
        if sld<=0 or sld/entry>0.20: continue
        assert leg["tp"]>1.0  # TP distance > SL distance always
        pos={"tag":leg["tag"],"kind":leg["kind"],"symbol":leg["sym"],
             "side":"LONG" if side==1 else "SHORT","entry":entry,
             "sl":entry-side*sld,"tp":entry+side*leg["tp"]*sld,"sl_dist":sld,
             "tp_r":leg["tp"],"opened_ts":now,"sig_ts":sig_ts,
             "max_hold_sec":120*3600,"peak":entry,
             "trail_r":0.3 if leg["comp"]=="trail0.3" else None,
             "be_r":0.3 if leg["comp"]=="be0.3" else (0.5 if leg["comp"]=="be0.5" else None),
             "be_armed":False,"risk_usd":RISK_USD}
        st["open"].append(pos); st["opened_total"]+=1; opened.append(pos)
    st["seen"]=sorted(seen)
    json.dump(st,open(STATE,"w"),indent=1)
    print(f"GEO cycle: opened {len(opened)} closed {len(closed)} open_total {len(st['open'])} "
          f"opened_total {st['opened_total']} equity ${st['equity']:.2f}")
    for p in opened:
        print(f" OPEN {p['tag']} {p['symbol']} {p['side']} entry {p['entry']} SL {p['sl']:.6g} TP {p['tp']:.6g}")
    for p in closed:
        print(f" CLOSE {p['tag']} {p['symbol']} {p['reason']} exit {p['exit']} pnl ${p['pnl_usd']}")

if __name__=="__main__":
    main()
