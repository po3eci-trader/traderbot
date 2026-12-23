"""BASKET100 forward paper book (owner orders 2026-12-22 03:20 + 03:21
Asia/Kabul): open 100 positions with the live bot strategy, waiting for
real signals, managed with strategy SL/TP; paper money only.

Faithfulness: a basket position opens ONLY on an actual live signal of an
ENABLED_TAGS leg (parsed from bot_trader.py, never imported/executed).
Signals are harvested from the bot's own logs each run:
  - blocked_signals.jsonl rows with enabled tag + sig_ts (every plan the
    bot generated but blocked: dedupe/cap/one-per-symbol/etc.), and
  - trade_journal.jsonl open events with enabled tag (plans bot opened).
Dedupe by tag+sig_ts (journal opens dedupe by tag+entry+ts bucket).
One position per signal/tag; multiple tags on same symbol allowed (that
is how 100 accumulates, mirroring the backtest stack). Entry = signal
entry price from the log; SL/TP/max_hold exactly as the strategy plan.
Risk $100/position = 1% of a separate $10,000 paper equity (owner order 2026-12-22). Cost 0.06% round
trip, same as hunt harness. Opens stop at 100 total; book then only
manages closes and prints the final report when all are closed.
Never touches bot_trader.py / state_trader.json. Refuses to run while a
bot_trader.py process is alive (log-read race + owner rule)."""
import ast, json, os, subprocess, sys, time, urllib.request, collections

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "basket100_state.json")
UA = {"User-Agent": "Mozilla/5.0"}
TARGET = 100
RISK_USD = 100.0  # 1% of $10,000 paper equity, owner order 2026-12-22
START_EQUITY = 10000.0
COST_PCT = 0.06

def bot_running():
    out = subprocess.run(["ps", "-eo", "pid=,comm=,args="],
                         capture_output=True, text=True).stdout
    me = str(os.getpid())
    for line in out.splitlines():
        p = line.split(None, 2)
        if len(p) == 3 and p[1].startswith("python") and "bot_trader.py" in p[2] and p[0] != me:
            return True
    return False

def enabled_tags():
    tree = ast.parse(open(os.path.join(HERE, "bot_trader.py")).read())
    for n in tree.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "ENABLED_TAGS":
            return {e.value for e in n.value.elts}
    raise RuntimeError("ENABLED_TAGS not found")

def price(sym):
    inst = f"{sym}-USDT-SWAP"
    req = urllib.request.Request(
        f"https://www.okx.com/api/v5/market/ticker?instId={inst}", headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        d = json.loads(r.read().decode())
    return float(d["data"][0]["last"])

def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    now = int(time.time())
    st = {"created_ts": now, "equity_start": START_EQUITY, "risk_usd": RISK_USD,
          "target": TARGET, "opened_total": 0, "seen": [], "open": [],
          "closed": [], "done": False, "final_reported": False}
    # seed seen with every pre-existing signal so only NEW signals open
    tags = enabled_tags(); seen = set()
    for fn, kind in (("blocked_signals.jsonl", "b"), ("trade_journal.jsonl", "j")):
        path = os.path.join(HERE, fn)
        if not os.path.exists(path): continue
        for line in open(path):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("tag") not in tags: continue
            if kind == "b" and r.get("sig_ts"):
                seen.add(f"{r['tag']}|{r['sig_ts']}")
            elif kind == "j" and r.get("event") == "open":
                seen.add(f"{r['tag']}|j{r.get('ts')}")
    st["seen"] = sorted(seen)
    return st

def harvest(st, tags):
    """New enabled-leg signals since creation, oldest first."""
    seen = set(st["seen"]); out = []
    path = os.path.join(HERE, "blocked_signals.jsonl")
    if os.path.exists(path):
        for line in open(path):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("tag") not in tags or not r.get("sig_ts"): continue
            key = f"{r['tag']}|{r['sig_ts']}"
            if key in seen or r["ts"] < st["created_ts"]: continue
            seen.add(key)
            out.append({"key": key, "tag": r["tag"], "symbol": r["symbol"],
                        "side": r["side"], "entry": r["entry"], "sl": r["sl"],
                        "tp": r["tp"], "sl_dist": r["sl_dist"],
                        "max_hold_sec": r.get("max_hold_sec") or 432000,
                        "sig_ts": r["sig_ts"], "src": "blocked:" + str(r.get("block_reason"))})
    path = os.path.join(HERE, "trade_journal.jsonl")
    if os.path.exists(path):
        for line in open(path):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("event") != "open" or r.get("tag") not in tags: continue
            key = f"{r['tag']}|j{r.get('ts')}"
            if key in seen or r["ts"] < st["created_ts"]: continue
            # same signal may also appear in blocked log under sig_ts key;
            # journal open ts is within one bot cycle of the signal bar end,
            # so skip if an identical tag+entry was just harvested
            if any(o["tag"] == r["tag"] and abs(o["entry"] - r["entry"]) / r["entry"] < 0.001
                   for o in out):
                seen.add(key); continue
            seen.add(key)
            out.append({"key": key, "tag": r["tag"], "symbol": r["symbol"],
                        "side": r["side"], "entry": r["entry"], "sl": r["sl"],
                        "tp": r["tp"], "sl_dist": abs(r["entry"] - r["sl"]),
                        "max_hold_sec": r.get("max_hold_sec") or 432000,
                        "sig_ts": r["ts"], "src": "journal:open"})
    st["seen"] = sorted(seen)
    return sorted(out, key=lambda o: o["sig_ts"])

def close_pnl(pos, exit_px):
    side = 1 if pos["side"] == "LONG" else -1
    ret_pct = side * (exit_px - pos["entry"]) / pos["entry"] * 100 - COST_PCT
    r = ret_pct / (pos["sl_dist"] / pos["entry"] * 100)
    return r, r * RISK_USD

def main():
    if bot_running():
        print("SKIP: bot_trader.py running"); return
    st = load_state(); tags = enabled_tags(); now = int(time.time())
    opened_now, closed_now = [], []
    # manage closes first
    prices = {}
    still = []
    for pos in st["open"]:
        sym = pos["symbol"]
        if sym not in prices:
            try: prices[sym] = price(sym)
            except Exception as e:
                print(f"price error {sym}: {e}"); prices[sym] = None
        px = prices[sym]; reason = None; exit_px = None
        if px is not None:
            if pos["side"] == "LONG":
                if px <= pos["sl"]: reason, exit_px = "SL", pos["sl"]
                elif pos["tp"] and px >= pos["tp"]: reason, exit_px = "TP", pos["tp"]
            else:
                if px >= pos["sl"]: reason, exit_px = "SL", pos["sl"]
                elif pos["tp"] and px <= pos["tp"]: reason, exit_px = "TP", pos["tp"]
            if reason is None and now - pos["opened_ts"] >= pos["max_hold_sec"]:
                reason, exit_px = "TIME", px
        if reason:
            r, usd = close_pnl(pos, exit_px)
            rec = dict(pos, exit=exit_px, exit_ts=now, reason=reason,
                       r=round(r, 4), pnl_usd=round(usd, 2))
            st["closed"].append(rec); closed_now.append(rec)
        else:
            still.append(pos)
    st["open"] = still
    # open on new signals until target
    if st["opened_total"] < TARGET:
        for sig in harvest(st, tags):
            if st["opened_total"] >= TARGET: break
            if not sig["sl"] or not sig["sl_dist"]: continue
            pos = dict(sig, opened_ts=now, risk_usd=RISK_USD,
                       n=st["opened_total"] + 1)
            st["open"].append(pos); opened_now.append(pos)
            st["opened_total"] += 1
    realized = sum(c["pnl_usd"] for c in st["closed"])
    equity = START_EQUITY + realized
    if st["opened_total"] >= TARGET and not st["open"]:
        st["done"] = True
    json.dump(st, open(STATE, "w"), indent=1)
    print(f"BASKET100 opened_total {st['opened_total']}/{TARGET} open {len(st['open'])} "
          f"closed {len(st['closed'])} realized ${realized:+.2f} equity ${equity:.2f}")
    for p in opened_now:
        print(f"OPEN #{p['n']} {p['symbol']} {p['side']} tag={p['tag']} entry {p['entry']} "
              f"SL {p['sl']:.6g} TP {p['tp']:.6g} max_hold {p['max_hold_sec']//3600}h src={p['src']}")
    for c in closed_now:
        print(f"CLOSE #{c['n']} {c['symbol']} {c['side']} tag={c['tag']} {c['reason']} "
              f"entry {c['entry']} exit {c['exit']:.6g} r {c['r']:+.3f} ${c['pnl_usd']:+.2f}")
    if st["done"] and not st["final_reported"]:
        cl = st["closed"]; wins = [c for c in cl if c["pnl_usd"] > 0]
        gw = sum(c["r"] for c in wins); gl = -sum(c["r"] for c in cl if c["r"] <= 0)
        print(f"FINAL BASKET100: {len(cl)} closed wins {len(wins)} losses {len(cl)-len(wins)} "
              f"WR {100*len(wins)/max(len(cl),1):.1f}% net {sum(c['r'] for c in cl):+.2f}R "
              f"${realized:+.2f} PF {gw/gl if gl>0 else 99:.2f} equity ${equity:.2f} "
              f"exits {dict(collections.Counter(c['reason'] for c in cl))}")
        st["final_reported"] = True
        json.dump(st, open(STATE, "w"), indent=1)

if __name__ == "__main__":
    main()
