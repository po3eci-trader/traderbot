#!/usr/bin/env python3
"""Hosted runner — INDEPENDENT of Muse (owner order 2026-12-23).
One locked cycle = bot + basket100 + geo, then Telegram signal report
(entry/TP/SL + closes) via telegram_notify.py env mode.
Env secrets on host only: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID. Paper only.
Usage: runner.py          -> trading cycle + signals
       runner.py health   -> daily 05:00 Kabul health report only
"""
import os, subprocess, sys, fcntl
HERE = os.path.dirname(os.path.abspath(__file__))
def run(script, *args):
    r = subprocess.run([sys.executable, os.path.join(HERE, script), *args], cwd=HERE,
                       capture_output=True, text=True, timeout=900)
    out = r.stdout + (("\nSTDERR: " + r.stderr[-500:]) if r.returncode else "")
    print(out)
    return out
def main():
    if len(sys.argv) > 1 and sys.argv[1] == "health":
        run("telegram_notify.py", "health"); return
    lock = open(os.path.join(HERE, ".runner.lock"), "w")
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print("skip: cycle already running"); return
    for script in ["bot_trader.py", "basket100.py", "geo_strategy.py"]:
        try: run(script)
        except Exception as e: print(f"{script} ERROR {e}")
    try: run("telegram_notify.py", "signals")
    except Exception as e: print(f"telegram signals ERROR {e}")
if __name__ == "__main__": main()
