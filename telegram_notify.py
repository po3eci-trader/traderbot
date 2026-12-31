#!/usr/bin/env python3
"""Telegram reports for the paper trader bot via @Po3eciTraderBot.

Owner order 2026-12-23: send every new signal (entry/TP/SL) to Telegram,
plus a daily 05:00 Asia/Kabul health report that the bot is alive.

Modes:
  signals  - send new main-account OPEN signals only (Entry/TP/SL, English; owner 2026-12-23)
             from trade_journal.jsonl since the saved watermark; silent if none
  health   - send the daily health report
  test     - send a one-off connection test message

Token lives in Secure Vault (custom.telegram-traderbot); surrogate inserted
RAW in the URL path (URL-quoting breaks the swap). Chat id is the owner's
private chat captured from his /start on 2026-12-23.
"""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta

try:
    sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
    from dynamic_credentials import dynamic_credential_entry, read_json_response
except Exception:  # hosted runner: env-token mode only
    dynamic_credential_entry = None
    def read_json_response(resp):
        return json.loads(resp.read().decode("utf-8"))

HERE = os.path.dirname(os.path.abspath(__file__))
CHAT_ID = 6466071915
STATE_PATH = os.path.join(HERE, "telegram_notify_state.json")
KABUL = timezone(timedelta(hours=4, minutes=30))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")


def send(text):
    # Hosted mode (GitHub Actions): token/chat from env secrets, no Muse needed.
    # Local mode: token from Secure Vault surrogate.
    env_tok = os.environ.get("TELEGRAM_BOT_TOKEN") or None
    chat_id = int(os.environ.get("TELEGRAM_CHAT_ID") or CHAT_ID)
    if env_tok:
        url = f"https://api.telegram.org/bot{env_tok}/sendMessage"
    else:
        entry = dynamic_credential_entry("custom.telegram-traderbot", "access_token")
        surrogate = str(entry["surrogate"]).strip()
        url = f"https://api.telegram.org/bot{surrogate}/sendMessage"
    req = urllib.request.Request(
        url,
        data=json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(req, timeout=10) as resp:
            out = read_json_response(resp)
    except urllib.error.HTTPError as e:
        out = json.loads(e.read().decode("utf-8", "replace"))
    if not out.get("ok"):
        raise RuntimeError(f"telegram send failed: {out}")
    tok2 = os.environ.get("TELEGRAM_BOT_TOKEN2") or None
    if tok2:  # second bot: 97% strategy + news signals (owner 2026-12-24)
        try:
            req2 = urllib.request.Request(
                f"https://api.telegram.org/bot{tok2}/sendMessage",
                data=json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8"),
                headers={"Content-Type": "application/json"})
            opener.open(req2, timeout=10).read()
        except Exception:
            pass
    return out["result"]["message_id"]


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


def load_state():
    if os.path.exists(STATE_PATH):
        return json.load(open(STATE_PATH))
    return {"watermark_ts": int(time.time()), "sent": []}


def save_state(st):
    st["sent"] = st.get("sent", [])[-500:]
    with open(STATE_PATH, "w") as f:
        json.dump(st, f)


def mode_signals():
    st = load_state()
    wm = st["watermark_ts"]
    sent_keys = set(st.get("sent", []))
    events = []
    path = os.path.join(HERE, "trade_journal.jsonl")
    for line in open(path):
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("account") != "main" or d.get("ts", 0) <= wm:
            continue
        if d.get("event") == "open":
            events.append(d)
        elif d.get("event") == "close" and d.get("reason") == "TP":
            events.append(d)  # owner 2026-12-26: report TP hit + price
    events.sort(key=lambda d: d["ts"])
    n = 0
    for d in events:
        key = f"{d['event']}|{d['ts']}|{d.get('tag')}|{d.get('symbol')}"
        if key in sent_keys:
            continue
        if d["event"] == "close":
            text = (
                f"✅ {d['symbol']} {d['side']} TP HIT\n"
                f"Entry: {fmt_price(d['entry'], d.get('symbol'))}\n"
                f"TP hit at: {fmt_price(d.get('exit'), d.get('symbol'))}"
            )
        else:
            arrow = "🟢" if d["side"] == "LONG" else "🔴"
            text = (
                f"{arrow} {d['symbol']} {d['side']}\n"
                f"Entry: {fmt_price(d['entry'], d.get('symbol'))}\n"
                f"TP: {fmt_price(d.get('tp'), d.get('symbol'))}\n"
                f"SL: {fmt_price(d.get('sl'), d.get('symbol'))}"
            )
        send(text)
        sent_keys.add(key)
        n += 1
    if events:
        st["watermark_ts"] = max(wm, max(d["ts"] for d in events))
    st["sent"] = sorted(sent_keys)
    save_state(st)
    print(f"signals sent: {n}")


def mode_health():
    now = datetime.now(KABUL)
    st = json.load(open(os.path.join(HERE, "state_trader.json")))
    main = st["accounts"]["main"]
    micro = st["accounts"]["micro"]
    pos = main.get("positions", [])
    pos_lines = "\n".join(
        f"• {p['symbol']} {p['side']} Entry {fmt_price(p['entry'], p.get('symbol'))} TP {fmt_price(p.get('tp'), p.get('symbol'))} SL {fmt_price(p.get('sl'), p.get('symbol'))}"
        for p in pos
    ) or "• No open signals"
    b = json.load(open(os.path.join(HERE, "basket100_state.json")))
    b_closed = b.get("closed", [])
    b_wins = sum(1 for c in b_closed if c.get("pnl_usd", 0) > 0)
    b_equity = b["equity_start"] + sum(c.get("pnl_usd", 0) for c in b_closed)
    g = json.load(open(os.path.join(HERE, "geo_state.json")))
    mtime = os.path.getmtime(os.path.join(HERE, "state_trader.json"))
    last_cycle = datetime.fromtimestamp(mtime, KABUL).strftime("%H:%M")
    text = (
        f"✅ Bot is healthy and running\n"
        f"{now.strftime('%Y-%m-%d %H:%M')} Kabul | Last cycle: {last_cycle}\n"
        f"Open signals ({len(pos)}):\n{pos_lines}"
    )
    mid = send(text)
    print(f"health sent: {mid}")


def mode_test():
    mid = send("✅ Connected. Signals (Entry / TP / SL) will be sent here in English.")
    print(f"test sent: {mid}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "signals"
    {"signals": mode_signals, "health": mode_health, "test": mode_test}[mode]()
