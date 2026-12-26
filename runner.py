#!/usr/bin/env python3
"""Hosted runner — INDEPENDENT of Muse (owner order 2026-12-23).
One locked cycle = bot + basket100 + geo, then Telegram signals
(Entry/TP/SL only, English) and signals.json for the MT5 EA.
Env secrets on host only: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID. Paper only.
Usage: runner.py          -> trading cycle + signals
       runner.py health   -> daily 05:00 Kabul health report only
"""
import os, subprocess, sys, fcntl, json, time
HERE = os.path.dirname(os.path.abspath(__file__))

def run(script, *args):
    _t0 = time.time()  # CADENCE FIX 2026-12-27: elapsed timing in log
    r = subprocess.run([sys.executable, os.path.join(HERE, script), *args], cwd=HERE,
                       capture_output=True, text=True, timeout=240)
    out = r.stdout + (("\nSTDERR: " + r.stderr[-500:]) if r.returncode else "")
    print(out)
    print(f"[timing] {script} {time.time()-_t0:.1f}s rc={r.returncode}")
    return out

def write_signals():
    """Publish main open positions as signals.json for the MT5 EA."""
    try:
        st = json.load(open(os.path.join(HERE, "state_trader.json")))
        pos = st["accounts"]["main"].get("positions", [])
        sigs = [{"symbol": p["symbol"], "side": p["side"], "entry": p["entry"],
                 "tp": p.get("tp"), "sl": p.get("sl"), "tag": p.get("tag", "")}
                for p in pos]
        json.dump(sigs, open(os.path.join(HERE, "signals.json"), "w"), indent=1)
        print(f"signals.json: {len(sigs)} open")
    except Exception as e:
        print("signals.json failed:", e)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "health":
        run("telegram_notify.py", "health"); return
    lock = open(os.path.join(HERE, ".runner.lock"), "w")
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print("skip: cycle already running"); return
    for script in ["bot_trader.py", "basket100.py", "geo_strategy.py", "all_markets.py", "pump_short.py"]:
        try: run(script)
        except Exception as e: print(f"{script} ERROR {e}")
    try: run("telegram_notify.py", "signals")
    except Exception as e: print(f"telegram signals ERROR {e}")
    write_signals()

if __name__ == "__main__": main()
