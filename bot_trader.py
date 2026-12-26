#!/usr/bin/env python3
"""
TraderBot v21 — paper/demo trader.
  v21 (2026-12-07, owner order: "the amount is still the same — increase
  the trade volume / number of trades so we find a precise strategy"):
  throughput raise ONLY — max open strategy positions per account 2 -> 6,
  per-position risk halved (main 1% -> 0.5%, micro 5% -> 2.5%) so the
  wider book's max simultaneous strategy risk is 6 x 0.5% = 3% (main)
  vs the old 2 x 1% = 2%, with the -3% daily halt unchanged. All 23 leg
  specs, SL gates, weekend bans, one-position-per-symbol and basket50
  handling are exactly as v20.
  v20 (2026-12-06, owner order: "make the bot better in every respect,
  profitability above all") wires the gold hunt's VALIDATED 20-leg stack
  (rounds 36-71, combined-equity tested on OKX 1y at 1%/leg sizing:
  2,773 trades/yr = 7.60 signals/day, WR 52.5%, PF 1.40, net +383.6R,
  unrounded DD 14.842% — gold_hunt_round71.json). The stack legs replace
  the v19 BB specs venue-by-venue (the combined DD math belongs to this
  exact composition) and the Donch15 leg becomes the ADX-filtered
  Donch(20) (the pending ADX swap). Full leg list with backtest numbers:
  gold_hunt_log.md, v20 entry. Kept from before: gold swing15y
  (Donchian(55) daily, 15y-validated), BTC btcswing (Donchian(55) daily,
  12y-validated), gold ICC 4H (owner order 2026-12-03).
  CRYPTO RSI profiles (BTC, ETH): PAUSED — failed the one-year test
    (PF 0.85-0.86); only the validated BTC/ETH tags run.
Accounts: main $1000 risk 0.5%, micro $5 risk 2.5%. PAPER ONLY, no keys.
  v22 (2026-12-09, owner order): the WR85-only stack goes live — new
  entries are gated to ENABLED_TAGS (the 8 live BB85-family legs plus 4
  new legs: ETH/BTC/AVAX 1H RSIRev and BNB BB85). Every other leg's plan
  functions stay in the file but never open; open positions of ANY tag
  keep being managed by manage() exactly as before. WR85 stack backtest
  (wr85_stack_test.json): 12 legs, 942t/yr = 2.58/day, blended WR 86.7%,
  PF 1.61, net +73.6R, DD 12.121%, both halves > 0. Risk architecture,
  state format, journal/blocked logging and console format unchanged
  from v21.
  v23 (2026-12-09, owner order): the WR95 Round-2 Champion B2 stack
  replaces the v22 entry set — ENABLED_TAGS is now exactly B2's 17 legs
  (wr95_round2.json: 1,009t/yr = 2.76/day, blended WR 90.09%, PF 1.78,
  net +76.9R, DD 10.881%, halves > 0, stress @0.12% passed). Only
  bb85avax carries over from v22; 16 legs are new: LINK x5 / ADA x1 /
  LTC x1 / ADA-BB x1 / XAU x1 RSIRev 1H, XRP RSIRev 15m x4 (max hold
  480 bars), and the BQ-pocket BTC x2 / ETH x1 RSIRev(5) 15/85 legs.
  plan_rsirev gained wb/mh_sec parameters (defaults = v22 behaviour);
  plan functions of gated-off legs stay in the file and never open.
  manage(), risk architecture, state format and logging unchanged.
  v23.1 (2026-12-09, owner order): ONE leg added to the B2 entry set —
  bb90au, gold at WR 90+: XAU 1H BB(28,2.0) cross-back + EMA200 gate,
  dual session 07-11 + 13-21, SL 5.5xATR, TP 0.2R, weekend ban, via
  plan_gold_bb (gold WR90 hunt, gold_wr90.json: 41t, WR 97.56%,
  PF 6.73, net +5.9R, DD 1.02%, Yahoo PF 2.06, stress @0.12% passed).
  Everything else unchanged from v23.
  v24 (2026-12-09, owner order: "wire everything useful"): the WR95
  Round-3 Champion B3 stack replaces the v23.1 entry set — ENABLED_TAGS
  is now exactly B3's 16 legs. Union test (union_wire_test.json, same
  combined-equity machinery as wr95_round3.py): U2 = B3 + bb90au = B3
  itself (B3 already contains the gold leg) — 761t/yr = 2.08/day,
  blended WR 92.12%, PF 2.242, net +74.1R, DD 7.327%, halves > 0,
  stress @0.12% passed (+56.7R, PF 1.928, worstQ +8.0R). U1 (A3 + B3
  union, 44 legs) failed on BOTH axes (WR 88.14% < 90.09%, DD 15.421%
  > 15%) so the DD-only trim clause did not apply; U3 = A3 failed its
  net bar (+201.2R vs > +201.7R on current data). 10 of B3's legs were
  already live (bb85avax, bb90au, rsirevlink5155, rsirevada410,
  rsirevltc410, XRP 15m x3, BQ BTC/ETH SL4); 6 are NEW — RSIRev(4) 1H
  on BTC (15/85 SL4 TP0.2; 10/90 SL4/SL5 TP0.2) and ETH (10/90 SL4
  TP0.2, SL4 TP0.25, SL5 TP0.2), via plan_rsirev with rsi_p=4. The
  v23.1 legs not in B3 (rsirevlink310/520/415/5154, rsirevau520,
  bb85ada, rsirevxrp15s5t25, rsirevbqbtc5) are gated off for new
  entries the same way. manage(), risk architecture, state format,
  journal/blocked logging and console format unchanged.
  v25 (2026-12-09, owner standing order: wire strict improvements
  automatically): the WR95 Round-5 Champion B5 stack replaces the v24
  entry set — ENABLED_TAGS is now exactly B5's 16 legs
  (wr95_round5.json: 750t/yr = 2.05/day, blended WR 92.27%, PF 2.355,
  net +76.0R, DD 5.104%, halves > 0, stress @0.12% passed +59.4R
  PF 2.036 worstQ +11.0R; reproduced in Round 6 on a moved tail at
  +75.5R, WR 92.27%). B5 beats B3 on all axes (WR +0.15pp, net +1.6R,
  DD -2.22pp). Diff vs B3: TWO legs added — AVAX 1H RSIRev(4) 10/90
  SL4 TP0.25 (rsirevavax4104t25) and SL5 TP0.2 (rsirevavax4105), via
  plan_rsirev with rsi_p=4 — and TWO legs gated off (rsirevbtc4105,
  rsirevbqeth4; their plan functions stay in the file and never open).
  The other 14 legs are unchanged. manage(), risk architecture, state
  format, journal/blocked logging and console format unchanged.
  v26 (2026-12-09, owner standing order: wire strict improvements
  automatically): the WR95 Round-9 Champion B8 stack replaces the v25
  entry set — ENABLED_TAGS is now exactly B8's 16 legs
  (wr95_round9.json: 750t/yr = 2.05/day, blended WR 92.27%, PF 2.28,
  net +74.1R, DD 5.734%, halves > 0, stress @0.12% passed +57.6R
  PF 1.972 worstQ +12.3R; confirmed in Round 8 first pass + Round 9
  reproduction on a moved tail). B8 beats the live B5 stack on WR
  (+0.13pp), net (+0.7R) and PF (+0.029) — strict improvement, second
  round running. Diff vs B5: ONE leg swap — OUT the thin LTC leg
  rsirevltc410 (Yahoo PF 0.93, load-bearing caveat removed), IN AVAX
  1H RSIRev(4) 10/90 SL4 TP0.2 (rsirevavax4104), via plan_rsirev with
  rsi_p=4 (same ARM 6a family as the other AVAX r4 legs). The other
  15 legs are unchanged; rsirevltc410's plan function stays in the
  file and never opens, and its open position (if any) keeps being
  managed by manage(). manage(), risk architecture, state format,
  journal/blocked logging and console format unchanged.
  v27 (2026-12-10, owner standing order: wire strict improvements
  automatically): B8 + ONE new leg — AVAX 1H Keltner fade
  (keltavax20: EMA20 +- 2.0xATR(14) cross-back-inside fade, EMA200
  gate, SL4xATR TP0.2R, max hold 120 bars, no weekend ban, no
  session window; hunt Q7 KELTFADE, wr95_round22.py ARM 24/26).
  Strict improvement over live B8 reproduced in WR95 Rounds 21+22
  (wr95_round22.json kelt_repro B8live+AVAX: 789t/yr = 2.16/day,
  blended WR 92.65%, PF 2.451, net +82.5R, DD 5.734%, halves > 0,
  stress @0.12% passed +65.5R PF 2.125 worstQ +13.4R; vs live B8
  WR 92.31% net +76.5R). Standalone leg: 35t/yr WR 100% +6.5R —
  THIN sample, zero losers in backtest; treat PF as fragile. The
  ETH kelt leg and the combined form were first-round in R22 and
  are NOT wired (await R23 reproduction). The other 16 B8 legs are
  unchanged. manage(), risk architecture, state format,
  journal/blocked logging and console format unchanged.
  v28 (2026-12-11, owner standing order: wire strict improvements
  automatically): v27 + ONE new leg — ETH 1H Keltner fade
  (kelteth20: EMA20 +- 2.0xATR(14) cross-back-inside fade, EMA200
  gate, SL3xATR TP0.25R, max hold 120 bars, no weekend ban, no
  session window; hunt Q7 KELTFADE, wr95_round22.py ARM 24/26,
  first-round in R22, reproduced R23 ARM 27a on a moved 1H tail).
  Strict improvement over live v27 (wr95_round23.json arm27
  v27+ETH: 823t/yr = 2.25/day, blended WR 92.71%, PF 2.495,
  net +87.9R, DD 5.734%, halves > 0, stress @0.12% passed +70.0R
  PF 2.164 worstQ +15.3R; vs live v27 WR 92.65% net +82.7R).
  Standalone leg: 34t/yr WR 94.1% PF 3.53 +5.2R — THIN sample,
  treat PF as fragile. The other 17 legs are unchanged.
  manage(), risk architecture, state format, journal/blocked
  logging and console format unchanged.
  v29 (2026-12-11, owner standing order: wire strict improvements
  automatically): v28 + ONE new leg — ETH 1H ConnorsRSI fade
  (crsieth8: ConnorsRSI(3,2,100) thr8/92 cross-back, EMA200 gate,
  SL5xATR TP0.15R, max hold 120 bars, no weekend ban, no session
  window; hunt Q11 CRSI, wr95_round26.py ARM 28b/29a, first-round
  in R25, reproduced R26 ARM 30a on a moved 1H tail). Strict
  improvement over live v28 (wr95_round26.json arm30 repro:
  876t/yr = 2.40/day, blended WR 92.81%, PF 2.517, net +92.4R,
  DD 5.734%, halves > 0, stress @0.12% passed +73.8R PF 2.184
  worstQ +14.1R; vs live v28 WR 92.71% net +88.1R). Standalone
  leg: 53t/yr WR 94.3% PF 2.82 +4.4R. The other 18 legs are unchanged.
  manage(), risk architecture, state format, journal/blocked
  logging and console format unchanged.
  v30 (2026-12-11, owner standing order: wire strict improvements
  automatically): v29 + TWO new legs — ETH 1H ConnorsRSI fades
  crsieth6 (thr6/94) + crsieth7 (thr7/93), EMA200 gate, SL5xATR
  TP0.15R, max hold 120 bars, no weekend ban, no session window
  (hunt Q11 CRSI, first-round WR95 R27, reproduced R28 ARM 31 on a
  moved 1H tail). Strict improvement over live v29
  (wr95_round28.json: 953t/yr = 2.61/day, blended WR 93.39%,
  PF 2.595, net +100.5R, DD 5.734%, halves > 0, stress @0.12%
  passed +80.6R PF 2.253 worstQ +13.4R; vs live v29 on the same
  window WR 93.15% net +92.9R). CAVEAT PLAIN: thr6/7/8 are
  same-family ETH CRSI with heavily overlapping signals —
  correlated stacking of one edge, and the live
  one-position-per-symbol cap will thin realized frequency vs
  backtest. The other 19 legs are unchanged. manage(), risk
  architecture, state format, journal/blocked logging and console
  format unchanged.
  v31 (2026-12-11, owner standing order: wire strict improvements
  automatically): v30 + ONE new leg — ETH 1H ConnorsRSI fade
  crsieth5 (thr5/95, EMA200 gate, SL5xATR TP0.15R, max hold 120
  bars, no weekend ban, no session window; hunt Q11 CRSI,
  first-round WR95 R28, reproduced R29 ARM 33a on a moved 1H
  tail). Strict improvement over live v30 (wr95_round29.json:
  972t/yr = 2.66/day, blended WR 93.52%, PF 2.64, net +103.3R,
  DD 5.734%, halves > 0, stress @0.12% passed +83.2R PF 2.293
  worstQ +13.8R; vs live v30 on the same window WR 93.39%
  net +100.7R). CAVEAT PLAIN: thr5/6/7/8 same-family ETH CRSI,
  heavily overlapping signals; thr5 standalone only ~19t/yr.
  The other 21 legs are unchanged. manage(), risk architecture,
  state format, journal/blocked logging and console format
  unchanged.
  v32 (2026-12-11, owner standing order: wire strict improvements
  automatically): v31 + THREE new independent-venue ConnorsRSI
  legs — crsiltc8 (LTC 1H thr8/92 SL5 TP0.2R), crsilink6 (LINK 1H
  thr6/94 SL5 TP0.15R), crsisol6 (SOL 1H thr6/94 SL6 TP0.25R),
  all EMA200-gated, max hold 120 bars, no weekend ban, no session
  window (hunt Q11 CRSI, first-round WR95 R29, reproduced R30
  ARM 34 on a moved 1H tail). Strict improvement over live v31
  (wr95_round30.json: 1,076t/yr = 2.95/day, blended WR 93.22%,
  PF 2.625, net +114.0R, DD 6.833%, halves > 0, stress @0.12%
  passed +92.7R PF 2.293 worstQ +13.5R; vs live v31 same window
  WR 93.21% net +102.9R). CAVEAT PLAIN: dWR is a +0.01pp hair
  (one trade) — the real gain is +11.1R net from three
  independent venues. The other 22 legs are unchanged. manage(),
  risk architecture, state format, journal/blocked logging and
  console format unchanged.
  v33 (2026-12-11, owner standing order: wire strict improvements
  automatically): v32 + ONE wider-TP twin leg — crsieth5t20 (ETH
  1H ConnorsRSI thr5/95 EMA200-gated SL5 TP0.2R, alongside the
  tp0.15 leg; hunt Q11 wider-TP arm, first-round WR95 R31,
  reproduced R32 on a moved 1H tail). Strict improvement over
  live v32 (wr95_round32.json: 1,095t/yr, blended WR 93.33%,
  PF 2.673, net +117.5R, DD 6.833%, halves > 0, stress @0.12%
  passed +95.9R; vs live v32 same window WR 93.22% net +113.9R).
  CAVEAT PLAIN: same signals as crsieth5 with a wider exit —
  live one-position-per-symbol cap will thin the realized gain.
  The other 25 legs are unchanged. manage(), risk architecture,
  state format, journal/blocked logging and console format
  unchanged.
  v34 (2026-12-11, owner standing order: wire strict improvements
  automatically): v33 + ONE wider-TP twin leg — crsieth5t25 (ETH
  1H ConnorsRSI thr5/95 EMA200-gated SL5 TP0.25R; first-round
  WR95 R33, reproduced R34). Strict improvement over live v33
  (wr95_round34.json: 1,114t/yr, blended WR 93.45%, PF 2.737,
  net +122.0R, DD 6.833%, halves > 0, stress @0.12% passed
  +100.1R PF 2.396 worstQ +14.7R; vs live v33 WR 93.33% net
  +117.5R). CAVEAT PLAIN: same signals as crsieth5/crsieth5t20
  with a wider exit — live cap will thin the realized gain.
  The other 26 legs are unchanged. manage(), risk architecture,
  state format, journal/blocked logging and console format
  unchanged.
  v35 (2026-12-12, owner standing order: wire strict improvements
  automatically): v34 + TWO independent-venue ConnorsRSI legs —
  crsiag5 (XAG 1H thr5/95 EMA200-gated SL5 TP0.15R, weekend ban
  ON as hunted) + crsisol5 (SOL 1H thr5/95 EMA200-gated SL6
  TP0.25R, no weekend ban), max hold 120 bars (hunt Q11 CRSI,
  first-round WR95 R35 ARM39, reproduced R36 ARM39 20/20 strict
  on a moved 1H tail). Strict improvement over live v34
  (wr95_round36.json: 1,145t/yr, blended WR 93.62%, PF 2.819,
  net +127.7R, DD 6.833%, halves > 0, stress @0.12% passed;
  vs live v34 WR 93.45% net +122.0R). CAVEAT PLAIN: both legs
  THIN (12-16t/yr standalone, tiny samples; AG Yahoo <30t
  unconfirmed, SOL Yahoo intact PF 1.21). plan_crsi gains a
  weekend_ban flag (default off — existing legs unchanged).
  The other 27 legs are unchanged. manage(), risk architecture,
  state format, journal/blocked logging and console format
  unchanged.
  v36 (2026-12-12, owner standing order: wire strict improvements
  automatically): v35 + TWO ConnorsRSI legs — crsiavax5 (AVAX 1H
  thr5/95 EMA200-gated SL5 TP0.15R, independent venue) +
  crsisol5t20 (SOL 1H thr5/95 EMA200-gated SL6 TP0.2R, second
  exit on the crsisol5 signal), max hold 120 bars, no weekend
  ban (hunt Q11 CRSI, first-round WR95 R36 ARM40 quad,
  reproduced R37 ARM41 7/15 strict vs live v35 on a moved 1H
  tail). Strict improvement over live v35 (wr95_round37.json:
  1,172t/yr, blended WR 93.77%, PF 2.883, net +132.3R,
  DD 6.833%, halves > 0, stress @0.12% passed +109.8R;
  vs live v35 WR 93.62% net +127.7R). CAVEAT PLAIN: both legs
  THIN (12-16t/yr); AVAX Yahoo <30t unconfirmed; SOL pair is
  same symbol/signal — live cap thins the realized gain.
  The other 29 legs are unchanged. manage(), risk architecture,
  state format, journal/blocked logging and console format
  unchanged.
  v37 (2026-12-12, owner standing order: wire strict improvements
  automatically): v36 + TWO ConnorsRSI legs, each individually
  reproduced strict vs live v36 — crsisol4 (SOL 1H thr4/96
  EMA200-gated SL6 TP0.25R) + crsieth5t30 (ETH 1H thr5/95
  EMA200-gated SL5 TP0.3R, fourth exit on the crsieth5 signal),
  max hold 120 bars, no weekend ban (hunt Q11 CRSI, first-round
  WR95 R37 ARM41, reproduced R38 ARM42 2/14 strict vs live v36
  on a moved 1H tail; combined pair first-round strict in R38).
  Each alone strict over live v36 (wr95_round38.json: +SOL4
  1,184t WR 93.83% net +135.2R; +ETH5tp0.3 1,191t WR 93.79%
  net +136.4R; pair WR 93.85% net +139.3R, DD 6.833%, stress
  @0.12% passed; vs live v36 WR 93.77% net +132.3R). CAVEAT
  PLAIN: thin legs (12-16t/yr); SOL4 is a second SOL signal
  beside crsisol5/crsisol5t20 — same-symbol overlap, live cap
  thins the realized gain; ETH5tp0.3 Yahoo intact.
  The other 31 legs are unchanged. manage(), risk architecture,
  state format, journal/blocked logging and console format
  unchanged.
  v38 (2026-12-12, owner standing order: wire strict improvements
  automatically): v37 + TWO ConnorsRSI legs — crsiag4 (XAG 1H
  thr4/96 EMA200-gated SL4 TP0.15R, weekend ban ON as hunted) +
  crsieth4 (ETH 1H thr4/96 EMA200-gated SL5 TP0.2R), max hold
  120 bars (hunt Q11 CRSI, first-round WR95 R39 ARM43,
  reproduced R40 ARM44 11/11 strict vs live v37).
  Backtest (wr95_round40.json): 1,222t WR 93.94% PF 2.997 net
  +142.3R DD 6.833% stress +119.1R PASS vs live v37 WR 93.85%
  net +139.3R. Gap to 95%: 1.06pp. CAVEAT PLAIN: thin legs
  (6-19t/yr); tail barely moved since R39, reproduction is
  same-window confirmation.
  The other 33 legs are unchanged. manage(), risk architecture,
  state format, journal/blocked logging and console format
  unchanged.
  v39 (2026-12-12, owner standing order: wire strict improvements
  automatically): v38 + TWO wider-TP second exits — crsisol4t30
  (SOL 1H thr4/96 EMA200-gated SL6 TP0.3R, second exit on the
  crsisol4 signal) + crsiavax5t20 (AVAX 1H thr5/95 EMA200-gated
  SL5 TP0.2R, second exit on the crsiavax5 signal), max hold
  120 bars, no weekend ban (hunt Q11 CRSI, first-round WR95
  R40 ARM44 quad, reproduced R41 ARM45 11/12 strict vs v38).
  Backtest (wr95_round41.json): 1,246t WR 94.06% PF 3.078 net
  +148.1R DD 6.833% stress +124.6R PASS vs live v38 WR 93.94%
  net +142.3R. Gap to 95%: 0.94pp. CAVEAT PLAIN: thin legs;
  second exits on existing signals — same-symbol overlap
  thins the realized gain; same-window reproduction.
  The other 35 legs are unchanged. manage(), risk architecture,
  state format, journal/blocked logging and console format
  unchanged.
"""
ENTRIES_PAUSED = False
PAUSED_SYMBOLS = {"BTC", "ETH"}  # crypto profiles failed the year test; gold swing (15y-validated) is live
# v22: only these tags may OPEN new positions (the WR85 stack). All other
# plan functions remain in the file and still generate plans/notes, but
# the entry loop skips them. manage() is untouched — positions of any
# tag (including gated-off ones) are managed and closed as before.
# v23 (2026-12-09): ENABLED_TAGS is now exactly the WR95 Round-2
# Champion B2 stack's 17 legs (wr95_round2.json). The v22 tags not in
# B2 are gated off for new entries the same way.
# v24 (2026-12-09): ENABLED_TAGS is now exactly the WR95 Round-3
# Champion B3 stack's 16 legs (wr95_round3.json / union_wire_test.json).
# Tags not in B3 are gated off for new entries the same way.
# v25 (2026-12-09): ENABLED_TAGS is now exactly the WR95 Round-5
# Champion B5 stack's 16 legs (wr95_round5.json). Diff vs B3: AVAX
# RSIRev(4) legs rsirevavax4104t25 / rsirevavax4105 added;
# rsirevbtc4105 / rsirevbqeth4 gated off for new entries the same way.
# v26 (2026-12-09): ENABLED_TAGS is now exactly the WR95 Round-9
# Champion B8 stack's 16 legs (wr95_round9.json). Diff vs B5: ONE leg
# swap — OUT rsirevltc410 (thin LTC), IN rsirevavax4104 (AVAX RSIRev(4)
# 10/90 SL4 TP0.2); the other 15 legs are unchanged.
# v27 (2026-12-10): B8's 16 legs + ONE addition — keltavax20 (AVAX 1H
# Keltner EMA20+-2.0ATR fade, EMA200 gate, SL4 TP0.2; WR95 R21+R22
# strict improvement, wr95_round22.json). 17 enabled tags.
# v28 (2026-12-11): v27's 17 legs + ONE addition — kelteth20 (ETH 1H
# Keltner EMA20+-2.0ATR fade, EMA200 gate, SL3 TP0.25; WR95 R22
# first-round + R23 ARM 27a moved-tail reproduction, strict
# improvement over live v27, wr95_round23.json). 18 enabled tags.
# v29 (2026-12-11): v28's 18 legs + ONE addition — crsieth8 (ETH 1H
# ConnorsRSI(3,2,100) thr8/92 cross-back fade, EMA200 gate, SL5
# TP0.15; WR95 R25 first-round + R26 ARM 30a moved-tail
# reproduction, strict improvement over live v28,
# wr95_round26.json). 19 enabled tags.
# v30 (2026-12-11): v29's 19 legs + TWO additions — crsieth6 +
# crsieth7 (ETH 1H ConnorsRSI thr6/94 + thr7/93, EMA200 gate, SL5
# TP0.15; WR95 R27 first-round + R28 ARM 31 moved-tail
# reproduction, strict improvement over live v29,
# wr95_round28.json). 21 enabled tags. CAVEAT: thr6/7/8 same-family
# heavily overlapping signals — correlated stacking of one edge.
# v31 (2026-12-11): v30's 21 legs + ONE addition — crsieth5 (ETH 1H
# ConnorsRSI thr5/95, EMA200 gate, SL5 TP0.15; WR95 R28 first-round
# + R29 ARM 33a moved-tail reproduction, strict improvement over
# live v30, wr95_round29.json). 22 enabled tags. CAVEAT: thr5/6/7/8
# same-family overlap; thr5 standalone only ~19t/yr.
# v32 (2026-12-11): v31's 22 legs + THREE additions — crsiltc8
# (LTC thr8 SL5 TP0.2) + crsilink6 (LINK thr6 SL5 TP0.15) +
# crsisol6 (SOL thr6 SL6 TP0.25), all ConnorsRSI EMA200-gated;
# WR95 R29 first-round + R30 ARM 34 moved-tail reproduction,
# strict improvement over live v31 (wr95_round30.json). 25 enabled
# tags. CAVEAT: dWR only +0.01pp hair; real gain is +11.1R net.
# v33 (2026-12-11): v32's 25 legs + ONE addition — crsieth5t20
# (ETH thr5 SL5 TP0.2, wider-TP twin of crsieth5); WR95 R31
# first-round + R32 moved-tail reproduction, strict improvement
# over live v32 (wr95_round32.json). 26 enabled tags. CAVEAT:
# same-signal overlap with crsieth5.
# v34 (2026-12-11): v33's 26 legs + ONE addition — crsieth5t25
# (ETH thr5 SL5 TP0.25, wider-TP twin); WR95 R33 first-round +
# R34 reproduction, strict improvement over live v33
# (wr95_round34.json). 27 enabled tags. CAVEAT: same-signal
# overlap with crsieth5/crsieth5t20.
# v35 (2026-12-12): v34's 27 legs + TWO additions — crsiag5
# (XAG thr5 SL5 TP0.15, weekend ban) + crsisol5 (SOL thr5 SL6
# TP0.25), independent venues; WR95 R35 first-round + R36
# reproduction 20/20 strict, strict improvement over live v34
# (wr95_round36.json). 29 enabled tags. CAVEAT: both legs thin
# (12-16t/yr); AG Yahoo unconfirmed (<30t).
# v36 (2026-12-12): v35's 29 legs + TWO additions — crsiavax5
# (AVAX thr5 SL5 TP0.15) + crsisol5t20 (SOL thr5 SL6 TP0.2,
# second exit); WR95 R36 first-round quad + R37 reproduction
# 7/15 strict vs v35 (wr95_round37.json). 31 enabled tags.
# CAVEAT: thin legs; AVAX Yahoo unconfirmed; SOL pair overlap.
# v37 (2026-12-12): v36's 31 legs + TWO additions — crsisol4
# (SOL thr4 SL6 TP0.25) + crsieth5t30 (ETH thr5 SL5 TP0.3,
# fourth exit); each reproduced strict vs v36 (WR95 R37
# first-round + R38 reproduction, wr95_round38.json; pair
# WR 93.85% +139.3R). 33 enabled tags. CAVEAT: thin legs;
# SOL same-symbol overlap.
# v38 (2026-12-12): v37's 33 legs + TWO additions — crsiag4
# (XAG thr4 SL4 TP0.15, weekend ban) + crsieth4 (ETH thr4
# SL5 TP0.2); reproduced strict vs v37 (WR95 R39 first-round
# + R40 11/11 reproduction, wr95_round40.json; WR 93.94%
# +142.3R). 35 enabled tags. CAVEAT: thin legs.
# v39 (2026-12-12): v38's 35 legs + TWO wider-TP second exits
# — crsisol4t30 (SOL thr4 SL6 TP0.3) + crsiavax5t20 (AVAX
# thr5 SL5 TP0.2); reproduced strict vs v38 (WR95 R40
# first-round + R41 11/12 reproduction, wr95_round41.json;
# WR 94.06% +148.1R, gap 0.94pp). 37 enabled tags.
# CAVEAT: thin legs; same-symbol overlap.
ENABLED_TAGS = {"bb85avax", "bb90au",
                "rsirevlink5155",
                "rsirevada410",
                "rsirevxrp15s6", "rsirevxrp15s5", "rsirevxrp15s4",
                "rsirevbqbtc4",
                "rsirevbtc4154", "rsirevbtc4104",
                "rsireveth4104", "rsireveth4104t25", "rsireveth4105",
                "rsirevavax4104", "rsirevavax4104t25", "rsirevavax4105",
                "keltavax20", "kelteth20", "crsieth8",
                "crsieth5", "crsieth6", "crsieth7",
                "crsiltc8", "crsilink6", "crsisol6",
                "crsieth5t20", "crsieth5t25",
                "crsiag5", "crsisol5",
                "crsiavax5", "crsisol5t20",
                "crsisol4", "crsieth5t30",
                "crsiag4", "crsieth4",
                "crsisol4t30", "crsiavax5t20",
                "crsieth4t25", "crsieth3", "crsieth3t25",
                "crsidoge4", "crsisol3", "crsiag3", "crsilink3", "crsibtc4",
                "crsiltc3", "crsiada3", "crsidoge3", "crsieth3t15", "crsiag3t20",
                "crsilink3t20", "crsisol3s5t20", "crsisol3s5t15", "crsidoge3t20", "crsiag4t20", "crsiada3t25", "crsisol3s5t25", "crsieth3t30", "crsisol3s5t35", "crsisol3s5t40", "crsisol3s5t45", "crsisol3s5t50", "crsisol3s5t55", "crsisol3s5t60", "crsidoge3t65", "crsisol3s5t30", "crsidoge3t75", "crsidoge3t80", "crsidoge3t85", "crsieth3s6t20", "crsieth3s6t25", "crsieth3s6t22", "crsisol35s6t20", "crsisol4s6t20", "crsisol4s6t22", "crsieth5s6t20", "crsieth5s6t22", "crsieth5s6t24", "crsieth5s55t24", "crsieth5s55t26", "crsieth5s5t26", "crsieth5s45t26", "crsieth5s45t28", "crsieth5s4t34", "crsieth5s35t34", "crsieth5s35t38", "crsieth5s3t38", "crsieth5s3t44", "crsieth5s3t46", "crsieth5s3t455", "crsieth5s3t458", "crsieth35s3t455", "crsieth45s3t455", "crsieth5s3t459", "crsieth475s3t46", "crsieth485s3t46", "crsieth495s3t46", "crsieth465s3t46", "crsieth435s3t46", "crsieth43s3t46", "kelteth185", "kelteth1825", "crsieth425s3t46", "crsiltc35s3t56", "kelteth22t32", "kelteth22t315", "kelteth22t3175", "kelteth22t31625", "kelteth22t31125", "kelteth22t310625", "kelteth22t311875", "kelteth22t313125", "kelteth22t3115625", "kelteth22t3121875", "kelteth22t3109375", "kelteth22t3103125", "kelteth22t309375", "kelteth22t3075", "kelteth22t30625", "kelteth22t305", "kelteth22t30375", "kelteth22t3025", "kelteth22t30125", "kelteth22t30", "kelteth22t29875", "kelteth22t2975", "kelteth22t29625", "kelteth22t295", "kelteth22t29375", "kelteth22t2925", "kelteth22t29125", "kelteth22t29", "kelteth22t28875", "kelteth22t2875", "kelteth22t28625", "kelteth22t285", "kelteth22t28375", "kelteth22t2825", "kelteth22t28125", "kelteth22t28", "kelteth22t27875", "kelteth22t2775", "kelteth22t27625", "kelteth22t275", "kelteth22t27375", "kelteth22t2725", "kelteth22t27125", "kelteth22t27", "kelteth22t26875", "kelteth22t2675", "kelteth22t26625", "kelteth22t265", "kelteth22t26375", "kelteth22t2625", "kelteth22t26125", "kelteth22t26", "kelteth22t25875", "kelteth22t2575", "kelteth22t25625", "kelteth22t255", "kelteth22t25375", "kelteth22t2525", "kelteth22t25125", "kelteth22t25", "kelteth22t24875", "kelteth22t2475", "kelteth22t24625", "kelteth22t245", "kelteth22t24375", "kelteth22t2425", "kelteth22t24125", "kelteth22t24", "kelteth22t23875", "kelteth22t2375", "kelteth22t23625", "kelteth22t235", "kelteth22t23375", "kelteth22t2325", "kelteth22t23125", "kelteth22t23", "kelteth22t22875", "kelteth22t2275", "kelteth22t22625", "kelteth22t225", "kelteth22t22375", "kelteth22t2225", "kelteth22t22125", "kelteth22t22", "kelteth22t21875", "kelteth22t2175", "kelteth22t21625", "kelteth22t215", "kelteth22t21375", "kelteth22t2125", "kelteth22t21125", "kelteth22t21", "kelteth22t20875", "kelteth22t2075", "kelteth22t20625", "kelteth22t205", "kelteth22t20375", "kelteth22t2025", "kelteth22t20125", "kelteth22t20", "kelteth22t19875", "kelteth22t1975", "kelteth22t19625", "kelteth22t195", "kelteth22t19375", "kelteth22t1925", "kelteth22t19125", "kelteth22t19", "kelteth22t18875", "kelteth22t1875", "kelteth22t18625"}
import json, math, os, time, urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_PATH = os.path.join(HERE, "state_trader.json")
UA = {"User-Agent": "Mozilla/5.0"}

# --- E1/E2 (2026-12-08, owner-approved experiments): additive logging only.
# Journal of opens/closes and a blocked-signal shadow log. Every write is
# try/except-guarded and can never raise or alter trading flow.
JOURNAL_PATH = os.path.join(HERE, "trade_journal.jsonl")
BLOCKED_PATH = os.path.join(HERE, "blocked_signals.jsonl")

def _journal(rec):
    try:
        with open(JOURNAL_PATH, "a") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception:
        pass

def _blocked_write(rec):
    try:
        with open(BLOCKED_PATH, "a") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception:
        pass

def _log_blocked(account, sym, plan, price, reason, sig_ts=None):
    try:
        if not isinstance(plan, dict) or not plan.get("tag") or price is None:
            return
        if plan["side"] == "LONG":
            sl = price - plan["sl_dist"]
            tp = price + plan["tp_dist"] if plan.get("tp_dist") else None
        else:
            sl = price + plan["sl_dist"]
            tp = price - plan["tp_dist"] if plan.get("tp_dist") else None
        _blocked_write({"ts": int(time.time()), "account": account,
                        "tag": plan.get("tag"), "symbol": sym, "side": plan.get("side"),
                        "entry": price, "sl": sl, "tp": tp,
                        "sl_dist": plan.get("sl_dist"), "tp_dist": plan.get("tp_dist"),
                        "trail_dist": plan.get("trail_dist"),
                        "max_hold_sec": plan.get("max_hold_sec"),
                        "block_reason": reason, "sig_ts": sig_ts})
    except Exception:
        pass

def _log_plans_blocked(account, plans_map, prices_map, reason):
    try:
        for s2, p2 in plans_map.items():
            cands2 = p2 if isinstance(p2, list) else [p2]
            for pl2 in cands2:
                if isinstance(pl2, dict):
                    _log_blocked(account, s2, pl2, prices_map.get(s2), reason)
    except Exception:
        pass

def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode())

def okx_candles(inst, bar="15m", limit=120):
    d = get_json(f"https://www.okx.com/api/v5/market/candles?instId={inst}&bar={bar}&limit={limit}")
    rows = list(reversed(d["data"]))
    return [(float(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in rows]

_FETCH_CACHE = {}
def _prefetch_all():
    """CADENCE FIX 2026-12-27: fetch every series main() needs in parallel
    threads up front. Behaviour identical: same URLs, same rows; a failed
    prefetch re-raises on access so existing try/except paths are unchanged.
    Sequential was ~118 OKX page requests; parallel cap 8."""
    from concurrent.futures import ThreadPoolExecutor
    jobs = [("XAU-USDT-SWAP","15m",300),("XAU-USDT-SWAP","1H",1500),
            ("XAU-USDT-SWAP","30m",2500),("XAU-USDT-SWAP","15m",1500),
            ("XAG-USDT-SWAP","1H",1500),("XAG-USDT-SWAP","30m",1500),
            ("BTC-USDT-SWAP","1H",1500),("BTC-USDT-SWAP","30m",2500),
            ("ETH-USDT-SWAP","1H",1500),("ETH-USDT-SWAP","30m",1500),
            ("SOL-USDT-SWAP","1H",1500),("SOL-USDT-SWAP","30m",2500),
            ("AVAX-USDT-SWAP","1H",1500),("AVAX-USDT-SWAP","30m",1500),
            ("XRP-USDT-SWAP","1H",1500),("XRP-USDT-SWAP","15m",1500),
            ("DOGE-USDT-SWAP","30m",1500),("DOGE-USDT-SWAP","1H",1500),
            ("BNB-USDT-SWAP","1H",1500),("LINK-USDT-SWAP","1H",1500),
            ("LTC-USDT-SWAP","1H",1500),("ADA-USDT-SWAP","1H",1500)]
    def one(job):
        try: _FETCH_CACHE[job] = _okx_candles_ts_raw(*job)
        except Exception as e: _FETCH_CACHE[job] = e
    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(one, jobs))

def okx_candles_ts(inst, bar="1H", total=1500):
    hit = _FETCH_CACHE.get((inst, bar, total))
    if isinstance(hit, Exception): raise hit
    if hit is not None: return hit
    return _okx_candles_ts_raw(inst, bar, total)

def _okx_candles_ts_raw(inst, bar="1H", total=1500):
    """Paged history fetch returning [ts, o, h, l, c] rows (oldest first)."""
    out = []; after = None
    while len(out) < total:
        url = f"https://www.okx.com/api/v5/market/history-candles?instId={inst}&bar={bar}&limit=300"
        if after: url += f"&after={after}"
        d = get_json(url)
        if not d["data"]: break
        out.extend(d["data"]); after = d["data"][-1][0]
    rows = [[int(x[0]) // 1000, float(x[1]), float(x[2]), float(x[3]), float(x[4])]
            for x in reversed(out)]
    return rows[-total:]

def yahoo_candles(interval="15m", rng="5d", symbol="GC=F"):
    d = get_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={rng}&interval={interval}")
    res = d["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    out = []
    for i, ts in enumerate(res["timestamp"]):
        o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
        if None in (o, h, l, c): continue
        out.append((float(o), float(h), float(l), float(c)))
    return out

def rsi_series(closes, p=14):
    out = [50.0] * len(closes)
    if len(closes) <= p: return out
    g = sum(max(closes[i] - closes[i - 1], 0.0) for i in range(1, p + 1)) / p
    l = sum(max(closes[i - 1] - closes[i], 0.0) for i in range(1, p + 1)) / p
    for i in range(p + 1, len(closes)):
        ch = closes[i] - closes[i - 1]
        g = (g * (p - 1) + max(ch, 0.0)) / p
        l = (l * (p - 1) + max(-ch, 0.0)) / p
        out[i] = 100.0 if l == 0 else 100.0 - 100.0 / (1.0 + g / l)
    return out

def atr_series(candles, p=14):
    n = len(candles); tr = [0.0] * n
    for i in range(1, n):
        h, l, pc = candles[i][1], candles[i][2], candles[i - 1][3]
        tr[i] = max(h - l, abs(h - pc), abs(l - pc))
    out = [0.0] * n
    if n > p:
        a = sum(tr[1:p + 1]) / p
        for i in range(p + 1, n):
            a = (a * (p - 1) + tr[i]) / p; out[i] = a
        for i in range(1, p + 1): out[i] = a
    return out

def ema_series(vals, p):
    out = [vals[0]] * len(vals)
    if len(vals) <= p: return out
    k = 2.0 / (p + 1); e = sum(vals[:p]) / p
    for i in range(p, len(vals)):
        e = vals[i] * k + e * (1 - k); out[i] = e
    for i in range(p): out[i] = e if i == p - 1 else vals[i]
    out[p - 1] = e
    return out

def load_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH) as f: return json.load(f)
    return {"accounts": {
        "main":  {"equity": 1000.0, "start": 1000.0, "positions": [], "log": [], "trades": 0, "wins": 0, "day": "", "day_start_equity": 1000.0},
        "micro": {"equity": 5.0,    "start": 5.0,    "positions": [], "log": [], "trades": 0, "wins": 0, "day": "", "day_start_equity": 5.0}}}

def manage(acct, prices, now_ts, acct_name=None):
    msgs = []; keep = []
    for p in acct["positions"]:
        price = prices.get(p["symbol"])
        if price is None: keep.append(p); continue
        long = p["side"] == "LONG"
        reason = None; exit_px = price
        if p.get("trail_dist"):
            # trailing stop (gold swing): ratchet the stop behind the best price
            if long:
                p["best"] = max(p.get("best", p["entry"]), price)
                p["sl"] = p["best"] - p["trail_dist"]
                if price <= p["sl"]: reason, exit_px = "TRAIL", price
            else:
                p["best"] = min(p.get("best", p["entry"]), price)
                p["sl"] = p["best"] + p["trail_dist"]
                if price >= p["sl"]: reason, exit_px = "TRAIL", price
        elif long:
            if price <= p["sl"]: reason, exit_px = "SL", p["sl"]
            elif price >= p["tp"]: reason, exit_px = "TP", p["tp"]
        else:
            if price >= p["sl"]: reason, exit_px = "SL", p["sl"]
            elif price <= p["tp"]: reason, exit_px = "TP", p["tp"]
        if reason is None and now_ts - p["opened_at"] > p.get("max_hold_sec", 86400):
            reason = "TIME"
        if reason:
            d = (exit_px - p["entry"]) / p["entry"] if long else (p["entry"] - exit_px) / p["entry"]
            gain = d * p["notional"]
            acct["equity"] += gain
            acct["trades"] = acct.get("trades", 0) + 1
            if gain > 0: acct["wins"] = acct.get("wins", 0) + 1
            acct["log"].append({"t": now_ts, "symbol": p["symbol"], "events": [f"{reason} {gain:+.2f}"]})
            _rm = None
            try:
                if not p.get("trail_dist"):
                    _rk = abs(p["entry"] - p["sl"]) / p["entry"] * p["notional"]
                    if _rk > 0: _rm = round(gain / _rk, 4)
            except Exception:
                _rm = None
            _journal({"event": "close", "ts": now_ts, "account": acct_name,
                      "tag": p.get("tag"), "symbol": p["symbol"], "side": p["side"],
                      "entry": p["entry"], "exit": exit_px, "reason": reason,
                      "pnl_usd": round(gain, 4), "r_multiple": _rm,
                      "notional": p.get("notional"), "margin": p.get("margin"),
                      "opened_at": p.get("opened_at")})
            msgs.append(f"CLOSE {p['symbol']} {p['side']} {reason} {gain:+.2f} USD")
        else:
            keep.append(p)
    acct["positions"] = keep
    return msgs

def plan_crypto(cs):
    closes = [c[3] for c in cs]
    r = rsi_series(closes); a = atr_series(cs)
    sig = None
    if r[-2] < 30.0 and r[-1] >= 30.0: sig = "LONG"
    elif r[-2] > 70.0 and r[-1] <= 70.0: sig = "SHORT"
    if not sig: return None, f"RSI {r[-1]:.1f}"
    sl_dist = 3.0 * a[-1]
    return {"side": sig, "sl_dist": sl_dist, "tp_dist": 3.0 * sl_dist, "max_hold_sec": 86400}, f"RSI {r[-1]:.1f} signal {sig}"

def bb_cross_back(closes, period, k):
    """Cross-back-inside signal on last CLOSED candle (-2) vs previous (-3)."""
    def bb(i):
        w = closes[i - period + 1:i + 1]; m = sum(w) / period
        sd = math.sqrt(sum((x - m) ** 2 for x in w) / period)
        return m + k * sd, m - k * sd
    up_prev, dn_prev = bb(len(closes) - 3)
    up_cur, dn_cur = bb(len(closes) - 2)
    c_prev, c_cur = closes[-3], closes[-2]
    if c_prev < dn_prev and c_cur >= dn_cur: return "LONG"
    if c_prev > up_prev and c_cur <= up_cur: return "SHORT"
    return None

def adx_series(cs, p=14):
    n = len(cs); h = [c[1] for c in cs]; l = [c[2] for c in cs]; cl = [c[3] for c in cs]
    out = [50.0] * n
    if n < 2 * p + 2: return out
    pdm = [0.0] * n; mdm = [0.0] * n; tr = [0.0] * n
    for i in range(1, n):
        up = h[i] - h[i - 1]; dn = l[i - 1] - l[i]
        pdm[i] = up if (up > dn and up > 0) else 0.0
        mdm[i] = dn if (dn > up and dn > 0) else 0.0
        tr[i] = max(h[i] - l[i], abs(h[i] - cl[i - 1]), abs(l[i] - cl[i - 1]))
    def wild(vals):
        o = [0.0] * n; s = sum(vals[1:p + 1])
        for i in range(p + 1, n):
            s = s - s / p + vals[i]; o[i] = s
        return o
    sp, sm, st = wild(pdm), wild(mdm), wild(tr)
    dx = [0.0] * n
    for i in range(p + 1, n):
        if st[i] > 0:
            pdi = 100.0 * sp[i] / st[i]; mdi = 100.0 * sm[i] / st[i]
            dx[i] = 100.0 * abs(pdi - mdi) / (pdi + mdi) if (pdi + mdi) > 0 else 0.0
    a = sum(dx[p + 1:2 * p + 2]) / p
    for i in range(2 * p + 2, n):
        a = (a * (p - 1) + dx[i]) / p; out[i] = a
    for i in range(p + 1, 2 * p + 2): out[i] = a
    return out

def plan_gold(cs):
    """GOLD SWING — the 15-year-validated solution (hunt round 7, 2026-12-03):
    Donchian(55) breakout on DAILY candles, exit = 2.5xATR trailing stop.
    15y GC=F (2011-2026): 78 trades, WR 44.9%, PF 1.83, net +20.2R,
    max DD 3.2% @1% risk, 10/15 years positive, both halves positive.
    cs = daily candles (Yahoo GC=F). Signal on last CLOSED day."""
    closes = [c[3] for c in cs]; highs = [c[1] for c in cs]; lows = [c[2] for c in cs]
    if len(closes) < 210: return None, "not enough daily candles"
    i = len(closes) - 2  # last closed day
    sig = None
    if closes[i] > max(highs[i - 55:i]): sig = "LONG"
    elif closes[i] < min(lows[i - 55:i]): sig = "SHORT"
    if not sig: return None, f"swing: no 55-day breakout (price {closes[-1]:.1f})"
    a = atr_series(cs)
    trail = 2.5 * a[i]
    return {"side": sig, "sl_dist": trail, "tp_dist": None, "trail_dist": trail,
            "max_hold_sec": 365 * 86400, "tag": "swing15y"}, f"Donchian(55) daily breakout {sig} [15y swing]"

def plan_btc_swing(cs):
    """BTC SWING — Donchian(55) + 2.5xATR trail on DAILY bars. Passed the
    long test on 12y of Yahoo BTC-USD (2014-2026, round 20): 121 trades,
    WR 55%, PF 1.62, +21.4R, DD 4.2%, 9/13 years +, both halves +.
    (BTC's 15m profiles stay paused — they failed the year test; this is
    a different, daily swing profile.) cs = Yahoo BTC-USD daily candles."""
    closes = [c[3] for c in cs]; highs = [c[1] for c in cs]; lows = [c[2] for c in cs]
    if len(closes) < 210: return None, "btcswing: not enough daily candles"
    i = len(closes) - 2
    sig = None
    if closes[i] > max(highs[i - 55:i]): sig = "LONG"
    elif closes[i] < min(lows[i - 55:i]): sig = "SHORT"
    if not sig: return None, f"btcswing: no 55-day breakout (price {closes[-1]:.0f})"
    a = atr_series(cs)
    trail = 2.5 * a[i]
    return {"side": sig, "sl_dist": trail, "tp_dist": None, "trail_dist": trail,
            "max_hold_sec": 365 * 86400, "tag": "btcswing"}, f"BTC Donchian(55) daily breakout {sig} [12y swing]"

def plan_gold_bb(rows, price, tp_mult=0.35, tag="bb85", bb_n=22, bb_k=2.0, sl_mult=4.0, h0=13, h1h=21,
                 win2=None, wb=True, mh_sec=120 * 3600):
    """BB cross-back + EMA200 trend gate + session-window entries — the
    hunt's bb_events recipe (WR85 family). Signal on the last CLOSED
    candle. rows = [ts,o,h,l,c] from OKX history. Per-venue specs are
    the hunt stack's (round 71): gold BB(24,1.75) NY(10,22) SL4 TP0.35
    weekend-banned; silver BB(18,1.75) NY(10,22) SL5 TP0.2 WB; BTC
    BB(26,1.75) NY(10,22) SL4 TP0.2; ETH BB(16,2.0) NY(10,22) SL5.75
    TP0.25; SOL BB(18,1.75) NY(13,21) SL5 TP0.25; SOL 30m BB(18,2.0)
    NY(10,22) SL4 TP0.25 MH240; AVAX BB(18,1.75) dual window
    (7-11 + 13-21) SL4 TP0.25; silver 30m BB(12,2.0) NY(13,21) SL4
    TP0.5 WB MH192. Crypto legs have NO weekend ban in the hunt."""
    if len(rows) < 260: return None, "bb: not enough candles", None
    C = [r[4] for r in rows]; H = [r[2] for r in rows]; L = [r[3] for r in rows]
    A = atr_series([(r[1], r[2], r[3], r[4]) for r in rows])
    E = ema_series(C, 200)
    i = len(rows) - 2  # last closed candle (final row is forming)
    dt = datetime.fromtimestamp(rows[i][0], timezone.utc)
    if wb and dt.weekday() >= 5: return None, "bb: weekend", None
    def bb(j):
        w = C[j - bb_n + 1:j + 1]; m = sum(w) / bb_n
        sd = math.sqrt(sum((x - m) ** 2 for x in w) / bb_n)
        return m + bb_k * sd, m - bb_k * sd
    up_c, dn_c = bb(i); up_p, dn_p = bb(i - 1)
    sig = None
    if C[i - 1] < dn_p and C[i] >= dn_c and C[i] > E[i]: sig = "LONG"
    elif C[i - 1] > up_p and C[i] <= up_c and C[i] < E[i]: sig = "SHORT"
    if not sig: return None, "bb: no cross-back", None
    in_win = (h0 <= dt.hour < h1h) or (win2 is not None and win2[0] <= dt.hour < win2[1])
    if not in_win: return None, "bb: signal outside session window", rows[i][0]
    sl_dist = sl_mult * A[i]
    return {"side": sig, "sl_dist": sl_dist, "tp_dist": tp_mult * sl_dist,
            "max_hold_sec": mh_sec, "tag": tag}, f"BB({bb_n},{bb_k}) trend+session signal {sig} [{tag}]", rows[i][0]

def plan_gold_donch15(rows, price):
    """Donchian(20) breakout + ADX(14) > 15 filter on OKX 15m — the hunt
    stack's Donch15_new leg (OPT4, rounds 25-27; part of every validated
    combined since round 26): SL 6xATR, TP 2.5R, max hold 96 bars.
    Round-71 re-run: 309t WR 47.9% PF 1.31 +39.0R DD 13.0%, latest-quarter
    PF 1.07 (vs the old Donch(50) leg's 0.99). Weekend ban. Signal on
    last CLOSED bar. (v20: replaces v19's Donch(50) SL6 TP2.0 — the
    owner-approved ADX swap.)"""
    if len(rows) < 120: return None, "donch15: not enough candles", None
    C = [r[4] for r in rows]; H = [r[2] for r in rows]; L = [r[3] for r in rows]
    A = atr_series([(r[1], r[2], r[3], r[4]) for r in rows])
    ADX = adx_series([(r[1], r[2], r[3], r[4]) for r in rows])
    i = len(rows) - 2
    dt = datetime.fromtimestamp(rows[i][0], timezone.utc)
    if dt.weekday() >= 5: return None, "donch15: weekend", None
    sig = None
    if C[i] > max(H[i - 20:i]): sig = "LONG"
    elif C[i] < min(L[i - 20:i]): sig = "SHORT"
    if not sig: return None, "donch15: no breakout", None
    if ADX[i] <= 15: return None, "donch15: ADX<=15 filter", None
    sl_dist = 6.0 * A[i]
    return {"side": sig, "sl_dist": sl_dist, "tp_dist": 2.5 * sl_dist,
            "max_hold_sec": 96 * 900, "tag": "donch15"}, f"Donchian(20) ADX>15 15m breakout {sig}", rows[i][0]

def icc_last_signal(rows4h, expire=40, busy_bars=45, live=False):
    """Sci's ICC state machine (see sci_icc.md / icc_backtest.py) run over
    bars [ts,o,h,l,c]; returns the LAST entry signal or None.
    NY-session entries only (bar start hour 13-21 UTC). expire/busy_bars
    are the hunt's run_icc parameters for the bar size (4H: 40/45;
    1H: 60/120). live=True also evaluates the final bar as an entry bar
    (the backtest loop stops one bar early only because it needs a
    future bar to simulate the exit; live extraction does not)."""
    n = len(rows4h)
    if n < 60: return None
    TS = [r[0] for r in rows4h]; H = [r[2] for r in rows4h]; L = [r[3] for r in rows4h]; C = [r[4] for r in rows4h]
    A = atr_series([(r[1], r[2], r[3], r[4]) for r in rows4h])
    PH = [None] * n; PL = [None] * n
    for i in range(2, n - 2):
        if all(H[i] > H[i - d] for d in (1, 2)) and all(H[i] >= H[i + d] for d in (1, 2)): PH[i] = H[i]
        if all(L[i] < L[i - d] for d in (1, 2)) and all(L[i] <= L[i + d] for d in (1, 2)): PL[i] = L[i]
    last_sh = last_sl = None; sh_hist = []; sl_hist = []
    state = None; busy = -1; last_sig = None
    for i in range(4, n if live else n - 1):
        j = i - 2; npl = nph = None
        if PH[j] is not None: last_sh = PH[j]; sh_hist.append((j, PH[j])); nph = (j, PH[j])
        if PL[j] is not None: last_sl = PL[j]; sl_hist.append((j, PL[j])); npl = (j, PL[j])
        if i <= busy: continue
        if last_sh is not None and C[i] > last_sh and C[i - 1] <= last_sh:
            if state is None or (state["side"] == 1 and last_sh > state["level"]) or state["side"] == -1:
                state = {"side": 1, "level": last_sh, "origin": last_sl, "corr_ext": L[i], "corr_pivot": None, "ind_i": i}
        elif last_sl is not None and C[i] < last_sl and C[i - 1] >= last_sl:
            if state is None or (state["side"] == -1 and last_sl < state["level"]) or state["side"] == 1:
                state = {"side": -1, "level": last_sl, "origin": last_sh, "corr_ext": H[i], "corr_pivot": None, "ind_i": i}
        if state is None: continue
        if i - state["ind_i"] > expire: state = None; continue
        side = state["side"]; lvl = state["level"]
        if side == 1:
            state["corr_ext"] = min(state["corr_ext"], L[i])
            if npl is not None and npl[0] > state["ind_i"] and (state["origin"] is None or npl[1] > state["origin"]):
                state["corr_pivot"] = npl[1]
            if state["origin"] is not None and C[i] < state["origin"]: state = None; continue
            if state["corr_pivot"] is not None and C[i] > lvl:
                hr = datetime.fromtimestamp(TS[i], timezone.utc).hour
                if not (13 <= hr < 21): state = None; continue
                entry = C[i]; sl = state["corr_ext"] - 0.1 * A[i]; risk = entry - sl
                if risk <= 0 or risk / entry > 0.08: state = None; continue
                tp = None
                for _, px in reversed(sh_hist):
                    if px > lvl * 1.0005: tp = px; break
                if tp is None or (tp - entry) < 1.0 * risk: tp = entry + 2.5 * risk
                last_sig = {"bar_i": i, "ts": TS[i], "side": "LONG", "entry": entry, "sl": sl, "tp": tp}
                busy = i + busy_bars; state = None
        else:
            state["corr_ext"] = max(state["corr_ext"], H[i])
            if nph is not None and nph[0] > state["ind_i"] and (state["origin"] is None or nph[1] < state["origin"]):
                state["corr_pivot"] = nph[1]
            if state["origin"] is not None and C[i] > state["origin"]: state = None; continue
            if state["corr_pivot"] is not None and C[i] < lvl:
                hr = datetime.fromtimestamp(TS[i], timezone.utc).hour
                if not (13 <= hr < 21): state = None; continue
                entry = C[i]; sl = state["corr_ext"] + 0.1 * A[i]; risk = sl - entry
                if risk <= 0 or risk / entry > 0.08: state = None; continue
                tp = None
                for _, px in reversed(sl_hist):
                    if px < lvl * 0.9995: tp = px; break
                if tp is None or (entry - tp) < 1.0 * risk: tp = entry - 2.5 * risk
                last_sig = {"bar_i": i, "ts": TS[i], "side": "SHORT", "entry": entry, "sl": sl, "tp": tp}
                busy = i + busy_bars; state = None
    return last_sig

def plan_gold_icc(rows1h, now_ts, price):
    """ICC live plan: resample OKX 1H -> 4H (UTC-aligned), take the signal
    only if it fired on the LAST CLOSED 4H bar. Returns (plan, note, sig_ts)."""
    groups = {}
    for r in rows1h:
        g = (r[0] // 14400) * 14400
        if g not in groups: groups[g] = [g, r[1], r[2], r[3], r[4]]
        else:
            groups[g][2] = max(groups[g][2], r[2]); groups[g][3] = min(groups[g][3], r[3]); groups[g][4] = r[4]
    bars = [groups[k] for k in sorted(groups)]
    if bars and bars[-1][0] + 14400 > now_ts: bars = bars[:-1]  # drop forming bar
    if len(bars) < 60: return None, "icc: not enough 4H bars", None
    sig = icc_last_signal(bars, live=True)
    if not sig: return None, "icc: no setup", None
    if sig["bar_i"] != len(bars) - 1:
        return None, f"icc: last signal {datetime.fromtimestamp(sig['ts'], timezone.utc):%m-%d %H:%M} UTC (stale)", sig["ts"]
    long = sig["side"] == "LONG"
    if long and (price <= sig["sl"] or price >= sig["tp"]): return None, "icc: signal already resolved", sig["ts"]
    if not long and (price >= sig["sl"] or price <= sig["tp"]): return None, "icc: signal already resolved", sig["ts"]
    sl_dist = abs(price - sig["sl"]); tp_dist = abs(sig["tp"] - price)
    if tp_dist < 0.8 * sl_dist: return None, "icc: R degraded — skip", sig["ts"]
    return {"side": sig["side"], "sl_dist": sl_dist, "tp_dist": tp_dist,
            "max_hold_sec": 45 * 4 * 3600, "tag": "icc"}, f"ICC 4H NY signal {sig['side']} [Sci]", sig["ts"]

def plan_gold_icc1h(rows1h, now_ts, price):
    """ICC on raw OKX 1H bars — the hunt stack's ICC leg (run_icc with
    max_hold 120, expire 60, NY session 13-21, weekend-banned input;
    round 14 / round 71 re-run: 57t WR 40.4% PF 1.28 +9.5R DD 6.8%).
    Signal only if it fired on the LAST CLOSED 1H bar."""
    bars = rows1h
    if bars and bars[-1][0] + 3600 > now_ts: bars = bars[:-1]  # drop forming bar
    bars = [r for r in bars if datetime.fromtimestamp(r[0], timezone.utc).weekday() < 5]
    if len(bars) < 60: return None, "icc1h: not enough 1H bars", None
    sig = icc_last_signal(bars, expire=60, busy_bars=120, live=True)
    if not sig: return None, "icc1h: no setup", None
    if sig["bar_i"] != len(bars) - 1:
        return None, f"icc1h: last signal {datetime.fromtimestamp(sig['ts'], timezone.utc):%m-%d %H:%M} UTC (stale)", sig["ts"]
    long = sig["side"] == "LONG"
    if long and (price <= sig["sl"] or price >= sig["tp"]): return None, "icc1h: signal already resolved", sig["ts"]
    if not long and (price >= sig["sl"] or price <= sig["tp"]): return None, "icc1h: signal already resolved", sig["ts"]
    sl_dist = abs(price - sig["sl"]); tp_dist = abs(sig["tp"] - price)
    if tp_dist < 0.8 * sl_dist: return None, "icc1h: R degraded — skip", sig["ts"]
    return {"side": sig["side"], "sl_dist": sl_dist, "tp_dist": tp_dist,
            "max_hold_sec": 120 * 3600, "tag": "icc1h"}, f"ICC 1H NY signal {sig['side']} [Sci]", sig["ts"]

def ema_rec(vals, p):
    """Recursive EMA seeded with the first value — the hunt's
    backtest_gold3.ema, used where the recipe is EMA-sensitive
    (MACD, 4H regime)."""
    k = 2.0 / (p + 1); out = [vals[0]]
    for v in vals[1:]: out.append(out[-1] + k * (v - out[-1]))
    return out

def regime_4h_at(rows, i):
    """The hunt's regime_4h evaluated at bar i: (regA_long, regB_long) of
    the last COMPLETED 4H bucket before bar i's bucket. regA: that
    bucket's close > its EMA200(4H closes); regB: EMA50 > EMA100 (4H)."""
    buckets = {}
    for r in rows: buckets[r[0] // 14400] = r[4]
    keys = sorted(buckets)
    closes4 = [buckets[k] for k in keys]
    E200 = ema_rec(closes4, 200); E50 = ema_rec(closes4, 50); E100 = ema_rec(closes4, 100)
    bi = keys.index(rows[i][0] // 14400)
    if bi < 1: return None, None
    return (closes4[bi - 1] > E200[bi - 1]), (E50[bi - 1] > E100[bi - 1])

def plan_donch_trail(rows, price, dn, margin, regime, sl_am, trail_am, bar_sec, mh_bars, tag, weekend_ban):
    """Donchian trailing legs — the hunt's trail_grid recipe (rounds
    36-47/62): breakout close beyond the dn-bar channel by margin x ATR,
    optional 4H regime gate (regA/regB), exit = trailing stop only
    (trail_am x ATR(entry) behind the best extreme, active from entry);
    position sizing uses sl_am x ATR as the R unit, exactly as the
    backtest's run_events_trail_r9 (for SL=trail configs sl_am ==
    trail_am). Max hold mh_bars bars. Signal on last CLOSED bar."""
    if len(rows) < 260: return None, "trail: not enough candles", None
    C = [r[4] for r in rows]; H = [r[2] for r in rows]; L = [r[3] for r in rows]
    A = atr_series([(r[1], r[2], r[3], r[4]) for r in rows])
    i = len(rows) - 2
    dt = datetime.fromtimestamp(rows[i][0], timezone.utc)
    if weekend_ban and dt.weekday() >= 5: return None, "trail: weekend", None
    a = A[i]
    sig = None
    if C[i] > max(H[i - dn:i]) + margin * a: sig = "LONG"
    elif C[i] < min(L[i - dn:i]) - margin * a: sig = "SHORT"
    if not sig: return None, "trail: no breakout", None
    if regime:
        ra, rb = regime_4h_at(rows, i)
        want = ra if regime == "A" else rb
        if want is None: return None, "trail: regime unknown", None
        if (sig == "LONG") != want: return None, "trail: regime filter", None
    return {"side": sig, "sl_dist": sl_am * a, "tp_dist": None, "trail_dist": trail_am * a,
            "max_hold_sec": mh_bars * bar_sec, "tag": tag}, \
        f"Donch({dn}) trail signal {sig} [{tag}]", rows[i][0]

def plan_volbreak(rows, price, dn, gate, sl_am, tp_r, tag, weekend_ban):
    """Volatility-breakout legs — the hunt's volbreak_events recipe
    (rounds 53-55): Donchian(dn) close breakout on 1H, optional
    ATR-expansion gate (ATR > median of the prior 50 ATRs), fixed
    SL sl_am x ATR / TP tp_r R, max hold 120 bars. Signal on last
    CLOSED bar."""
    if len(rows) < 260: return None, "vb: not enough candles", None
    C = [r[4] for r in rows]; H = [r[2] for r in rows]; L = [r[3] for r in rows]
    A = atr_series([(r[1], r[2], r[3], r[4]) for r in rows])
    i = len(rows) - 2
    dt = datetime.fromtimestamp(rows[i][0], timezone.utc)
    if weekend_ban and dt.weekday() >= 5: return None, "vb: weekend", None
    sig = None
    if C[i] > max(H[i - dn:i]): sig = "LONG"
    elif C[i] < min(L[i - dn:i]): sig = "SHORT"
    if not sig: return None, "vb: no breakout", None
    if gate == "exp":
        w = sorted(A[i - 50:i])
        if not (A[i] > w[len(w) // 2]): return None, "vb: ATR-expansion gate", None
    sl_dist = sl_am * A[i]
    return {"side": sig, "sl_dist": sl_dist, "tp_dist": tp_r * sl_dist,
            "max_hold_sec": 120 * 3600, "tag": tag}, \
        f"VolBreak dn{dn} signal {sig} [{tag}]", rows[i][0]

def plan_macdhist(rows, price, sl_am=4.5, tp_r=2.0, tag="macdhistsol"):
    """MACD-histogram turning-point leg — the hunt's macd_hist_events
    recipe (rounds 70-71): LONG when the MACD(12,26,9) histogram ticks
    up from a local trough while MACD < 0 and close > EMA200; SHORT
    mirrored. SOL 1H stack spec: SL 4.5xATR, TP 2.0R, max hold 120
    bars, no weekend ban. Standalone: 75t WR 50.7% PF 1.50 +15.9R.
    Signal on last CLOSED bar."""
    if len(rows) < 260: return None, "macdhist: not enough candles", None
    C = [r[4] for r in rows]
    A = atr_series([(r[1], r[2], r[3], r[4]) for r in rows])
    E12 = ema_rec(C, 12); E26 = ema_rec(C, 26); E200 = ema_rec(C, 200)
    macd = [E12[j] - E26[j] for j in range(len(C))]
    sigl = ema_rec(macd, 9)
    hist = [macd[j] - sigl[j] for j in range(len(C))]
    i = len(rows) - 2
    sig = None
    if hist[i] > hist[i - 1] and hist[i - 1] <= hist[i - 2] and macd[i] < 0 and C[i] > E200[i]: sig = "LONG"
    elif hist[i] < hist[i - 1] and hist[i - 1] >= hist[i - 2] and macd[i] > 0 and C[i] < E200[i]: sig = "SHORT"
    if not sig: return None, "macdhist: no turning point", None
    sl_dist = sl_am * A[i]
    return {"side": sig, "sl_dist": sl_dist, "tp_dist": tp_r * sl_dist,
            "max_hold_sec": 120 * 3600, "tag": tag}, \
        f"MACDHist(12,26,9) signal {sig} [{tag}]", rows[i][0]

def plan_rsirev(rows, price, rsi_p, lo, hi, sl_mult, tp_mult, tag, wb=False, mh_sec=None):
    """RSI-reversion legs — the hunt's rsi_rev_events recipe (rounds
    98-107; BN10/BL sections of hunt_wr85_r132.py, re-run in
    wr85_stack_test.py): LONG when RSI(p) crosses back UP through lo
    while close > EMA200; SHORT when RSI(p) crosses back DOWN through
    hi while close < EMA200. Indicators are the hunt's own
    (backtest_gold3 rsi == rsi_series here; EMA200 is the recursive
    ema_rec, exactly the hunt's ema). Fixed SL sl_mult x ATR / TP
    tp_mult R, max hold 120 bars (1H), NO weekend ban (the hunt runs
    these legs unbanned). Signal on last CLOSED bar. Specs (OKX 1y):
    ETH RSIRev(3) 10/90 SL6 TP0.24 — 98t WR 88.8% PF 2.21 +10.8R;
    BTC RSIRev(5) 20/80 SL4 TP0.25 — 81t WR 90.1% PF 2.12 +8.5R;
    AVAX RSIRev(5) 20/80 SL4 TP0.25 — 87t WR 86.2% PF 1.57 +6.4R.
    v23: wb=True applies the hunt's weekend ban (the XAU leg —
    wr95_round2.py ARM 1a runs metals banned); mh_sec overrides the
    max hold (the XRP 15m legs: 480 bars x 900s, the hunt's MH480)."""
    if len(rows) < 260: return None, "rsirev: not enough candles", None
    C = [r[4] for r in rows]
    A = atr_series([(r[1], r[2], r[3], r[4]) for r in rows])
    R = rsi_series(C, rsi_p)
    E = ema_rec(C, 200)
    i = len(rows) - 2  # last closed candle (final row is forming)
    if wb and datetime.fromtimestamp(rows[i][0], timezone.utc).weekday() >= 5:
        return None, "rsirev: weekend", None
    sig = None
    if R[i - 1] < lo and R[i] >= lo and C[i] > E[i]: sig = "LONG"
    elif R[i - 1] > hi and R[i] <= hi and C[i] < E[i]: sig = "SHORT"
    if not sig: return None, "rsirev: no cross-back", None
    sl_dist = sl_mult * A[i]
    return {"side": sig, "sl_dist": sl_dist, "tp_dist": tp_mult * sl_dist,
            "max_hold_sec": mh_sec if mh_sec is not None else 120 * 3600, "tag": tag}, \
        f"RSIRev({rsi_p}) {lo}/{hi} signal {sig} [{tag}]", rows[i][0]

def plan_keltfade(rows, price, k=2.0, sl_mult=4.0, tp_mult=0.2, tag="keltavax20"):
    """Keltner fade leg — the hunt's kelt_events recipe (Q7 KELTFADE,
    wr95_round22.py ARM 24, reproduced ARM 26): LONG when close crosses
    back UP inside the lower band EMA20 - k*ATR(14) after closing below
    it, while close > EMA200; SHORT when close crosses back DOWN inside
    the upper band EMA20 + k*ATR(14) after closing above it, while
    close < EMA200. Indicators are the hunt's own (backtest_gold3 ema
    == ema_rec here, atr == atr_series). Fixed SL sl_mult x ATR / TP
    tp_mult R, max hold 120 bars (1H), NO weekend ban (crypto venue),
    NO session window. Signal on last CLOSED bar. v27 spec (OKX 1y):
    AVAX 1H k2.0 gated SL4 TP0.2 — 35t WR 100% +6.5R standalone
    (thin sample, zero losers); B8+leg WR 92.65% net +82.5R
    (wr95_round22.json)."""
    if len(rows) < 260: return None, "keltfade: not enough candles", None
    C = [r[4] for r in rows]
    A = atr_series([(r[1], r[2], r[3], r[4]) for r in rows])
    E20 = ema_rec(C, 20); E200 = ema_rec(C, 200)
    i = len(rows) - 2  # last closed candle (final row is forming)
    if A[i] <= 0 or A[i - 1] <= 0: return None, "keltfade: ATR<=0", None
    up, dn = E20[i] + k * A[i], E20[i] - k * A[i]
    up1, dn1 = E20[i - 1] + k * A[i - 1], E20[i - 1] - k * A[i - 1]
    sig = None
    if C[i - 1] < dn1 and C[i] >= dn and C[i] > E200[i]: sig = "LONG"
    elif C[i - 1] > up1 and C[i] <= up and C[i] < E200[i]: sig = "SHORT"
    if not sig: return None, "keltfade: no cross-back", None
    sl_dist = sl_mult * A[i]
    return {"side": sig, "sl_dist": sl_dist, "tp_dist": tp_mult * sl_dist,
            "max_hold_sec": 120 * 3600, "tag": tag}, \
        f"KeltFade EMA20+-{k}ATR signal {sig} [{tag}]", rows[i][0]

def crsi_series(closes):
    """ConnorsRSI(3,2,100) — the hunt's crsi_series verbatim
    (wr95_round26.py ARM 28b): (RSI(3) + RSI(2) of the up/down streak
    + 100-bar percent-rank of 1-bar ROC) / 3. rsi_series here ==
    backtest_gold3.rsi exactly."""
    import bisect as _bisect
    n = len(closes)
    r3 = rsi_series(closes, 3)
    streak = [0.0] * n
    for i in range(1, n):
        if closes[i] > closes[i - 1]:
            streak[i] = streak[i - 1] + 1 if streak[i - 1] > 0 else 1.0
        elif closes[i] < closes[i - 1]:
            streak[i] = streak[i - 1] - 1 if streak[i - 1] < 0 else -1.0
        else:
            streak[i] = 0.0
    r_streak = rsi_series(streak, 2)
    roc = [0.0] * n
    for i in range(1, n):
        roc[i] = (closes[i] - closes[i - 1]) / closes[i - 1] * 100 \
            if closes[i - 1] else 0.0
    pr = [50.0] * n; win = []
    for i in range(n):
        _bisect.insort(win, roc[i])
        if len(win) > 100:
            del win[_bisect.bisect_left(win, roc[i - 100])]
        if i >= 100:
            pr[i] = _bisect.bisect_left(win, roc[i]) / len(win) * 100
    return [(r3[i] + r_streak[i] + pr[i]) / 3.0 for i in range(n)]

def plan_crsi(rows, price, lo=8.0, sl_mult=5.0, tp_mult=0.15,
              tag="crsieth8", weekend_ban=False):
    """ConnorsRSI fade leg — the hunt's crsi_events recipe (Q11 CRSI,
    wr95_round26.py ARM 28b/29a, reproduced ARM 30a): LONG when
    ConnorsRSI(3,2,100) crosses back UP through lo after closing
    below it, while close > EMA200; SHORT when it crosses back DOWN
    through 100-lo after closing above it, while close < EMA200.
    Indicators are the hunt's own (rsi_series == backtest_gold3.rsi,
    ema_rec == ema, atr_series == atr). Fixed SL sl_mult x ATR / TP
    tp_mult R, max hold 120 bars (1H), NO weekend ban (crypto venue),
    NO session window. Signal on last CLOSED bar. v29 spec (OKX 1y):
    ETH 1H thr8/92 gated SL5 TP0.15 — standalone 53t WR 94.3% PF 2.82
    +4.4R; v28+leg 876t WR 92.81% net +92.4R (wr95_round26.json
    arm30 repro)."""
    if len(rows) < 260: return None, "crsi: not enough candles", None
    C = [r[4] for r in rows]
    A = atr_series([(r[1], r[2], r[3], r[4]) for r in rows])
    E200 = ema_rec(C, 200); sig_series = crsi_series(C)
    i = len(rows) - 2  # last closed candle (final row is forming)
    if weekend_ban and datetime.fromtimestamp(
            rows[i][0], timezone.utc).weekday() >= 5:
        return None, "crsi: weekend ban", None
    if A[i] <= 0: return None, "crsi: ATR<=0", None
    hi = 100.0 - lo
    sig = None
    if sig_series[i - 1] < lo and sig_series[i] >= lo and C[i] > E200[i]:
        sig = "LONG"
    elif sig_series[i - 1] > hi and sig_series[i] <= hi and C[i] < E200[i]:
        sig = "SHORT"
    if not sig: return None, "crsi: no cross-back", None
    sl_dist = sl_mult * A[i]
    return {"side": sig, "sl_dist": sl_dist, "tp_dist": tp_mult * sl_dist,
            "max_hold_sec": 120 * 3600, "tag": tag}, \
        f"ConnorsRSI thr{lo:g}/{hi:g} signal {sig} [{tag}]", rows[i][0]

# --- NEWS LAYER (owner order 2026-12-24: signals = analysis + news) ---
_NEWS_ALIASES = {"BTC":["bitcoin","btc"],"ETH":["ethereum","eth "],"SOL":["solana","sol "],
 "XRP":["xrp","ripple"],"ADA":["cardano","ada "],"DOGE":["dogecoin","doge"],"LINK":["chainlink","link "],
 "LTC":["litecoin","ltc"],"AVAX":["avalanche","avax"],"BNB":["bnb","binance coin"],
 "XAU":["gold","xau"],"XAG":["silver","xag"]}
_NEWS_POS = ["etf inflow","inflows","approval","approved","partnership","launch","surge","rally",
 "record high","adoption","upgrade","bullish","accumulat","buying","breakout","all-time high"]
_NEWS_NEG = ["hack","exploit","lawsuit","charges","ban ","outflow","crash","plunge","liquidation",
 "fraud","investigation","rejection","rejected","bearish","unlock","sell-off","selloff","delay"]
def news_sentiment(state, now_ts):
    """Headline sentiment per symbol from public RSS. Cached 30 min in state.
    Returns {sym: score}. Fail-safe: any error -> {} (bot trades on analysis alone)."""
    cache = state.get("news_cache") or {}
    if cache.get("ts") and now_ts - cache["ts"] < 1800:
        return cache.get("scores", {})
    scores = {}
    try:
        import re as _re
        titles = []
        for url in ("https://www.coindesk.com/arc/outboundfeeds/rss/",
                    "https://cointelegraph.com/rss",
                    "https://decrypt.co/feed"):
            try:
                req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
                raw = urllib.request.urlopen(req, timeout=6).read().decode("utf-8","ignore")
                titles += [t.lower() for t in _re.findall(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", raw, _re.S)]
            except Exception:
                continue
        for sym, aliases in _NEWS_ALIASES.items():
            sc = 0
            for t in titles:
                if any(a in t for a in aliases):
                    sc += sum(1 for w in _NEWS_POS if w in t)
                    sc -= sum(1 for w in _NEWS_NEG if w in t)
            if sc: scores[sym] = sc
        state["news_cache"] = {"ts": now_ts, "scores": scores, "n": len(titles)}
    except Exception:
        return {}
    return scores


def main():
    now = datetime.now(timezone.utc); now_ts = int(time.time())
    today = now.strftime("%Y-%m-%d")
    state = load_state()
    _prefetch_all()  # CADENCE FIX 2026-12-27
    NEWS = news_sentiment(state, now_ts)
    report = [f"=== TraderBot v21  {now.strftime('%Y-%m-%d %H:%M UTC')} ==="]
    plans = {}; prices = {}
    for sym in ("BTC", "ETH"):
        try:
            cs = okx_candles(f"{sym}-USDT-SWAP")
            prices[sym] = cs[-1][3]
            plan, note = plan_crypto(cs)
            if plan: plans[sym] = plan
            report.append(f"{sym} price {prices[sym]:.4g} {note}")
            if sym == "BTC":
                try:
                    bd = yahoo_candles("1d", "15y", "BTC-USD")
                    bplan, bnote = plan_btc_swing(bd)
                    if bplan: plans["BTC"] = bplan
                    report.append(f"    {bnote}")
                except Exception as e: report.append(f"    btcswing data error: {e}")
        except Exception as e: report.append(f"{sym} data error: {e}")
    try:
        m15 = okx_candles_ts("XAU-USDT-SWAP", "15m", 300)
        prices["XAU"] = m15[-1][4]
        xau_plans = []
        gd = yahoo_candles("1d", "2y")
        plan, note = plan_gold(gd)
        if plan: xau_plans.append(plan)
        report.append(f"XAU price {prices['XAU']:.2f} {note}")
        try:
            h1 = okx_candles_ts("XAU-USDT-SWAP", "1H", 1500)
            bplan, bnote, bsig = plan_gold_bb(h1, prices["XAU"], tp_mult=0.35, tag="bb85",
                                              bb_n=24, bb_k=1.75, sl_mult=4.0, h0=10, h1h=22)
            if bplan and bsig != state.get("bb_sig_ts"):
                xau_plans.append(bplan); state["bb_sig_ts"] = bsig
                report.append(f"    {bnote}")
            elif bplan:
                _log_blocked("global", "XAU", bplan, prices["XAU"], "dedupe_consumed", bsig)
            gplan, gnote, gsig = plan_gold_bb(h1, prices["XAU"], tp_mult=0.2, tag="bb90au",
                                              bb_n=28, bb_k=2.0, sl_mult=5.5, h0=7, h1h=11,
                                              win2=(13, 21))
            if gplan and gsig != state.get("bb90au_sig_ts"):
                xau_plans.append(gplan); state["bb90au_sig_ts"] = gsig
                report.append(f"    {gnote}")
            elif gplan:
                _log_blocked("global", "XAU", gplan, prices["XAU"], "dedupe_consumed", gsig)
            iplan, inote, isig = plan_gold_icc(h1, now_ts, prices["XAU"])
            if iplan and isig != state.get("icc_sig_ts"):
                xau_plans.append(iplan); state["icc_sig_ts"] = isig
                report.append(f"    {inote}")
            elif iplan:
                _log_blocked("global", "XAU", iplan, prices["XAU"], "dedupe_consumed", isig)
            i1plan, i1note, i1sig = plan_gold_icc1h(h1, now_ts, prices["XAU"])
            if i1plan and i1sig != state.get("icc1h_sig_ts"):
                xau_plans.append(i1plan); state["icc1h_sig_ts"] = i1sig
                report.append(f"    {i1note}")
            elif i1plan:
                _log_blocked("global", "XAU", i1plan, prices["XAU"], "dedupe_consumed", i1sig)
            vplan, vnote, vsig = plan_volbreak(h1, prices["XAU"], dn=10, gate="none",
                                               sl_am=5.0, tp_r=2.0, tag="vb1au", weekend_ban=True)
            if vplan and vsig != state.get("vb1au_sig_ts"):
                xau_plans.append(vplan); state["vb1au_sig_ts"] = vsig
                report.append(f"    {vnote}")
            elif vplan:
                _log_blocked("global", "XAU", vplan, prices["XAU"], "dedupe_consumed", vsig)
            rplan, rnote, rsig = plan_rsirev(h1, prices["XAU"], rsi_p=5, lo=20, hi=80,
                                             sl_mult=6.0, tp_mult=0.2, tag="rsirevau520", wb=True)
            if rplan and rsig != state.get("rsirevau520_sig_ts"):
                xau_plans.append(rplan); state["rsirevau520_sig_ts"] = rsig
                report.append(f"    {rnote}")
            elif rplan:
                _log_blocked("global", "XAU", rplan, prices["XAU"], "dedupe_consumed", rsig)
        except Exception as e: report.append(f"    1H data error: {e}")
        try:
            au30 = okx_candles_ts("XAU-USDT-SWAP", "30m", 2500)
            tplan, tnote, tsig = plan_donch_trail(au30, prices["XAU"], dn=20, margin=0.5, regime="A",
                                                  sl_am=3.0, trail_am=3.0, bar_sec=1800, mh_bars=192,
                                                  tag="au30trail", weekend_ban=True)
            if tplan and tsig != state.get("au30trail_sig_ts"):
                xau_plans.append(tplan); state["au30trail_sig_ts"] = tsig
                report.append(f"    {tnote}")
            elif tplan:
                _log_blocked("global", "XAU", tplan, prices["XAU"], "dedupe_consumed", tsig)
        except Exception as e: report.append(f"    au30trail error: {e}")
        try:
            dplan, dnote, dsig = plan_gold_donch15(m15, prices["XAU"])
            if dplan and dsig != state.get("donch_sig_ts"):
                xau_plans.append(dplan); state["donch_sig_ts"] = dsig
                report.append(f"    {dnote}")
            elif dplan:
                _log_blocked("global", "XAU", dplan, prices["XAU"], "dedupe_consumed", dsig)
        except Exception as e: report.append(f"    donch15 error: {e}")
        try:
            m15f = okx_candles_ts("XAU-USDT-SWAP", "15m", 1500)
            fplan, fnote, fsig = plan_gold_bb(m15f, prices["XAU"], tp_mult=0.65, tag="bb15m",
                                              bb_n=14, bb_k=2.25, sl_mult=4.0, h0=10, h1h=22)
            if fplan and fsig != state.get("bb15m_sig_ts"):
                xau_plans.append(fplan); state["bb15m_sig_ts"] = fsig
                report.append(f"    {fnote} [BB15m]")
            elif fplan:
                _log_blocked("global", "XAU", fplan, prices["XAU"], "dedupe_consumed", fsig)
        except Exception as e: report.append(f"    bb15m error: {e}")
        if xau_plans: plans["XAU"] = xau_plans
    except Exception as e: report.append(f"XAU data error: {e}")
    try:
        xh1 = okx_candles_ts("XAG-USDT-SWAP", "1H", 1500)
        prices["XAG"] = xh1[-1][4]
        xag_plans = []
        splan, snote, ssig = plan_gold_bb(xh1, prices["XAG"], tp_mult=0.2, tag="bb85xag",
                                          bb_n=18, bb_k=1.75, sl_mult=5.0, h0=10, h1h=22)
        if splan and ssig != state.get("bbxag_sig_ts"):
            xag_plans.append(splan); state["bbxag_sig_ts"] = ssig
            report.append(f"XAG {snote}")
        else:
            if splan: _log_blocked("global", "XAG", splan, prices["XAG"], "dedupe_consumed", ssig)
            report.append(f"XAG price {prices['XAG']:.2f} {snote}")
        cplan, cnote, csig = plan_crsi(xh1, prices["XAG"], lo=5.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsiag5",
                                       weekend_ban=True)
        if cplan and csig != state.get("crsiag5_sig_ts"):
            xag_plans.append(cplan); state["crsiag5_sig_ts"] = csig
            report.append(f"XAG {cnote}")
        elif cplan:
            _log_blocked("global", "XAG", cplan, prices["XAG"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(xh1, prices["XAG"], lo=4.0,
                                       sl_mult=4.0, tp_mult=0.15, tag="crsiag4",
                                       weekend_ban=True)
        if cplan and csig != state.get("crsiag4_sig_ts"):
            xag_plans.append(cplan); state["crsiag4_sig_ts"] = csig
            report.append(f"XAG {cnote}")
        elif cplan:
            _log_blocked("global", "XAG", cplan, prices["XAG"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(xh1, prices["XAG"], lo=3.0,
                                       sl_mult=4.0, tp_mult=0.15, tag="crsiag3",
                                       weekend_ban=True)
        if cplan and csig != state.get("crsiag3_sig_ts"):
            xag_plans.append(cplan); state["crsiag3_sig_ts"] = csig
            report.append(f"XAG {cnote}")
        elif cplan:
            _log_blocked("global", "XAG", cplan, prices["XAG"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(xh1, prices["XAG"], lo=3.0,
                                       sl_mult=4.0, tp_mult=0.2, tag="crsiag3t20",
                                       weekend_ban=True)
        if cplan and csig != state.get("crsiag3t20_sig_ts"):
            xag_plans.append(cplan); state["crsiag3t20_sig_ts"] = csig
            report.append(f"XAG {cnote}")
        elif cplan:
            _log_blocked("global", "XAG", cplan, prices["XAG"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(xh1, prices["XAG"], lo=4.0,
                                       sl_mult=4.0, tp_mult=0.2, tag="crsiag4t20",
                                       weekend_ban=True)
        if cplan and csig != state.get("crsiag4t20_sig_ts"):
            xag_plans.append(cplan); state["crsiag4t20_sig_ts"] = csig
            report.append(f"XAG {cnote}")
        elif cplan:
            _log_blocked("global", "XAG", cplan, prices["XAG"], "dedupe_consumed", csig)
        try:
            ag30 = okx_candles_ts("XAG-USDT-SWAP", "30m", 1500)
            gplan, gnote, gsig = plan_gold_bb(ag30, prices["XAG"], tp_mult=0.5, tag="bb30xag",
                                              bb_n=12, bb_k=2.0, sl_mult=4.0, h0=13, h1h=21,
                                              mh_sec=96 * 3600)
            if gplan and gsig != state.get("bb30xag_sig_ts"):
                xag_plans.append(gplan); state["bb30xag_sig_ts"] = gsig
                report.append(f"XAG {gnote} [BB30m]")
            elif gplan:
                _log_blocked("global", "XAG", gplan, prices["XAG"], "dedupe_consumed", gsig)
        except Exception as e: report.append(f"XAG 30m error: {e}")
        if xag_plans: plans["XAG"] = xag_plans
    except Exception as e: report.append(f"XAG data error: {e}")
    try:
        bh1 = okx_candles_ts("BTC-USDT-SWAP", "1H", 1500)
        prices["BTC"] = bh1[-1][4]
        cplan, cnote, csig = plan_gold_bb(bh1, prices["BTC"], tp_mult=0.2, tag="bb85btc",
                                          bb_n=26, bb_k=1.75, sl_mult=4.0, h0=10, h1h=22, wb=False)
        if cplan and csig != state.get("bbbtc_sig_ts"):
            cur = plans.get("BTC")
            plans["BTC"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [cplan]
            state["bbbtc_sig_ts"] = csig
            report.append(f"BTC {cnote} [BB85-BTC]")
        elif cplan:
            _log_blocked("global", "BTC", cplan, prices["BTC"], "dedupe_consumed", csig)
        rplan, rnote, rsig = plan_rsirev(bh1, prices["BTC"], rsi_p=5, lo=20, hi=80,
                                         sl_mult=4.0, tp_mult=0.25, tag="rsirevbtc")
        if rplan and rsig != state.get("rsirevbtc_sig_ts"):
            cur = plans.get("BTC")
            plans["BTC"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [rplan]
            state["rsirevbtc_sig_ts"] = rsig
            report.append(f"BTC {rnote}")
        elif rplan:
            _log_blocked("global", "BTC", rplan, prices["BTC"], "dedupe_consumed", rsig)
        for bqtag, bqsl in (("rsirevbqbtc4", 4.0), ("rsirevbqbtc5", 5.0)):
            qplan, qnote, qsig = plan_rsirev(bh1, prices["BTC"], rsi_p=5, lo=15, hi=85,
                                             sl_mult=bqsl, tp_mult=0.25, tag=bqtag)
            if qplan and qsig != state.get(f"{bqtag}_sig_ts"):
                cur = plans.get("BTC")
                plans["BTC"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [qplan]
                state[f"{bqtag}_sig_ts"] = qsig
                report.append(f"BTC {qnote}")
            elif qplan:
                _log_blocked("global", "BTC", qplan, prices["BTC"], "dedupe_consumed", qsig)
        for r4tag, r4lo, r4hi, r4sl, r4tp in (("rsirevbtc4154", 15, 85, 4.0, 0.2),
                                              ("rsirevbtc4104", 10, 90, 4.0, 0.2),
                                              ("rsirevbtc4105", 10, 90, 5.0, 0.2)):
            qplan, qnote, qsig = plan_rsirev(bh1, prices["BTC"], rsi_p=4, lo=r4lo, hi=r4hi,
                                             sl_mult=r4sl, tp_mult=r4tp, tag=r4tag)
            if qplan and qsig != state.get(f"{r4tag}_sig_ts"):
                cur = plans.get("BTC")
                plans["BTC"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [qplan]
                state[f"{r4tag}_sig_ts"] = qsig
                report.append(f"BTC {qnote}")
            elif qplan:
                _log_blocked("global", "BTC", qplan, prices["BTC"], "dedupe_consumed", qsig)
        cplan, cnote, csig = plan_crsi(bh1, prices["BTC"], lo=4.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsibtc4")
        if cplan and csig != state.get("crsibtc4_sig_ts"):
            cur = plans.get("BTC")
            plans["BTC"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [cplan]
            state["crsibtc4_sig_ts"] = csig
            report.append(f"BTC {cnote}")
        elif cplan:
            _log_blocked("global", "BTC", cplan, prices["BTC"], "dedupe_consumed", csig)
    except Exception as e: report.append(f"BTC BB85 error: {e}")
    try:
        b30 = okx_candles_ts("BTC-USDT-SWAP", "30m", 2500)
        prices["BTC"] = b30[-1][4]
        tplan, tnote, tsig = plan_donch_trail(b30, prices["BTC"], dn=55, margin=0.0, regime="A",
                                              sl_am=3.0, trail_am=3.0, bar_sec=1800, mh_bars=192,
                                              tag="btc30trail", weekend_ban=False)
        if tplan and tsig != state.get("btc30trail_sig_ts"):
            cur = plans.get("BTC")
            plans["BTC"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [tplan]
            state["btc30trail_sig_ts"] = tsig
            report.append(f"BTC {tnote}")
        elif tplan:
            _log_blocked("global", "BTC", tplan, prices["BTC"], "dedupe_consumed", tsig)
    except Exception as e: report.append(f"BTC 30m trail error: {e}")
    try:
        eh1 = okx_candles_ts("ETH-USDT-SWAP", "1H", 1500)
        prices["ETH"] = eh1[-1][4]
        eth_plans = []
        eplan, enote, esig = plan_gold_bb(eh1, prices["ETH"], tp_mult=0.25, tag="bb85eth",
                                          bb_n=16, bb_k=2.0, sl_mult=5.75, h0=10, h1h=22, wb=False)
        if eplan and esig != state.get("bbeth_sig_ts"):
            eth_plans.append(eplan); state["bbeth_sig_ts"] = esig
            report.append(f"ETH {enote} [BB85-ETH]")
        elif eplan:
            _log_blocked("global", "ETH", eplan, prices["ETH"], "dedupe_consumed", esig)
        rplan, rnote, rsig = plan_rsirev(eh1, prices["ETH"], rsi_p=3, lo=10, hi=90,
                                         sl_mult=6.0, tp_mult=0.24, tag="rsireveth")
        if rplan and rsig != state.get("rsireveth_sig_ts"):
            eth_plans.append(rplan); state["rsireveth_sig_ts"] = rsig
            report.append(f"ETH {rnote}")
        elif rplan:
            _log_blocked("global", "ETH", rplan, prices["ETH"], "dedupe_consumed", rsig)
        qplan, qnote, qsig = plan_rsirev(eh1, prices["ETH"], rsi_p=5, lo=15, hi=85,
                                         sl_mult=4.0, tp_mult=0.25, tag="rsirevbqeth4")
        if qplan and qsig != state.get("rsirevbqeth4_sig_ts"):
            eth_plans.append(qplan); state["rsirevbqeth4_sig_ts"] = qsig
            report.append(f"ETH {qnote}")
        elif qplan:
            _log_blocked("global", "ETH", qplan, prices["ETH"], "dedupe_consumed", qsig)
        for r4tag, r4lo, r4hi, r4sl, r4tp in (("rsireveth4104", 10, 90, 4.0, 0.2),
                                              ("rsireveth4104t25", 10, 90, 4.0, 0.25),
                                              ("rsireveth4105", 10, 90, 5.0, 0.2)):
            qplan, qnote, qsig = plan_rsirev(eh1, prices["ETH"], rsi_p=4, lo=r4lo, hi=r4hi,
                                             sl_mult=r4sl, tp_mult=r4tp, tag=r4tag)
            if qplan and qsig != state.get(f"{r4tag}_sig_ts"):
                eth_plans.append(qplan); state[f"{r4tag}_sig_ts"] = qsig
                report.append(f"ETH {qnote}")
            elif qplan:
                _log_blocked("global", "ETH", qplan, prices["ETH"], "dedupe_consumed", qsig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.0,
                                           sl_mult=3.0, tp_mult=0.25, tag="kelteth20")
        if kplan and ksig != state.get("kelteth20_sig_ts"):
            eth_plans.append(kplan); state["kelteth20_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=8.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsieth8")
        if cplan and csig != state.get("crsieth8_sig_ts"):
            eth_plans.append(cplan); state["crsieth8_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        for crtag, crlo, crtp in (("crsieth5", 5.0, 0.15),
                                  ("crsieth5t20", 5.0, 0.2),
                                  ("crsieth5t25", 5.0, 0.25),
                                  ("crsieth5t30", 5.0, 0.3),
                                  ("crsieth6", 6.0, 0.15),
                                  ("crsieth7", 7.0, 0.15),
                                  ("crsieth4", 4.0, 0.2),
                                  ("crsieth4t25", 4.0, 0.25),
                                  ("crsieth3", 3.0, 0.2),
                                  ("crsieth3t25", 3.0, 0.25),
                                  ("crsieth3t15", 3.0, 0.15), ("crsieth3t30", 3.0, 0.3)):
            cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=crlo,
                                           sl_mult=5.0, tp_mult=crtp, tag=crtag)
            if cplan and csig != state.get(f"{crtag}_sig_ts"):
                eth_plans.append(cplan); state[f"{crtag}_sig_ts"] = csig
                report.append(f"ETH {cnote}")
            elif cplan:
                _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=3.0,
                                       sl_mult=6.0, tp_mult=0.2, tag="crsieth3s6t20")
        if cplan and csig != state.get("crsieth3s6t20_sig_ts"):
            eth_plans.append(cplan); state["crsieth3s6t20_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=3.0,
                                       sl_mult=6.0, tp_mult=0.25, tag="crsieth3s6t25")
        if cplan and csig != state.get("crsieth3s6t25_sig_ts"):
            eth_plans.append(cplan); state["crsieth3s6t25_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=3.0,
                                       sl_mult=6.0, tp_mult=0.22, tag="crsieth3s6t22")
        if cplan and csig != state.get("crsieth3s6t22_sig_ts"):
            eth_plans.append(cplan); state["crsieth3s6t22_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=6.0, tp_mult=0.2, tag="crsieth5s6t20")
        if cplan and csig != state.get("crsieth5s6t20_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s6t20_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=6.0, tp_mult=0.22, tag="crsieth5s6t22")
        if cplan and csig != state.get("crsieth5s6t22_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s6t22_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=6.0, tp_mult=0.24, tag="crsieth5s6t24")
        if cplan and csig != state.get("crsieth5s6t24_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s6t24_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=5.5, tp_mult=0.24, tag="crsieth5s55t24")
        if cplan and csig != state.get("crsieth5s55t24_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s55t24_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=5.5, tp_mult=0.26, tag="crsieth5s55t26")
        if cplan and csig != state.get("crsieth5s55t26_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s55t26_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=5.0, tp_mult=0.26, tag="crsieth5s5t26")
        if cplan and csig != state.get("crsieth5s5t26_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s5t26_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=4.5, tp_mult=0.26, tag="crsieth5s45t26")
        if cplan and csig != state.get("crsieth5s45t26_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s45t26_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=4.5, tp_mult=0.28, tag="crsieth5s45t28")
        if cplan and csig != state.get("crsieth5s45t28_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s45t28_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=4.0, tp_mult=0.34, tag="crsieth5s4t34")
        if cplan and csig != state.get("crsieth5s4t34_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s4t34_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=3.5, tp_mult=0.34, tag="crsieth5s35t34")
        if cplan and csig != state.get("crsieth5s35t34_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s35t34_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=3.5, tp_mult=0.38, tag="crsieth5s35t38")
        if cplan and csig != state.get("crsieth5s35t38_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s35t38_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=3.0, tp_mult=0.38, tag="crsieth5s3t38")
        if cplan and csig != state.get("crsieth5s3t38_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s3t38_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=3.0, tp_mult=0.44, tag="crsieth5s3t44")
        if cplan and csig != state.get("crsieth5s3t44_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s3t44_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=3.0, tp_mult=0.46, tag="crsieth5s3t46")
        if cplan and csig != state.get("crsieth5s3t46_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s3t46_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=3.0, tp_mult=0.455, tag="crsieth5s3t455")
        if cplan and csig != state.get("crsieth5s3t455_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s3t455_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=3.0, tp_mult=0.458, tag="crsieth5s3t458")
        if cplan and csig != state.get("crsieth5s3t458_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s3t458_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        for _lo, _tag in ((3.5, "crsieth35s3t455"), (4.5, "crsieth45s3t455")):
            cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=_lo,
                                           sl_mult=3.0, tp_mult=0.455, tag=_tag)
            if cplan and csig != state.get(_tag + "_sig_ts"):
                eth_plans.append(cplan); state[_tag + "_sig_ts"] = csig
                report.append(f"ETH {cnote}")
            elif cplan:
                _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=5.0,
                                       sl_mult=3.0, tp_mult=0.459, tag="crsieth5s3t459")
        if cplan and csig != state.get("crsieth5s3t459_sig_ts"):
            eth_plans.append(cplan); state["crsieth5s3t459_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=4.75,
                                       sl_mult=3.0, tp_mult=0.46, tag="crsieth475s3t46")
        if cplan and csig != state.get("crsieth475s3t46_sig_ts"):
            eth_plans.append(cplan); state["crsieth475s3t46_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=4.85,
                                       sl_mult=3.0, tp_mult=0.46, tag="crsieth485s3t46")
        if cplan and csig != state.get("crsieth485s3t46_sig_ts"):
            eth_plans.append(cplan); state["crsieth485s3t46_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=4.95,
                                       sl_mult=3.0, tp_mult=0.46, tag="crsieth495s3t46")
        if cplan and csig != state.get("crsieth495s3t46_sig_ts"):
            eth_plans.append(cplan); state["crsieth495s3t46_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=4.65,
                                       sl_mult=3.0, tp_mult=0.46, tag="crsieth465s3t46")
        if cplan and csig != state.get("crsieth465s3t46_sig_ts"):
            eth_plans.append(cplan); state["crsieth465s3t46_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=4.35,
                                       sl_mult=3.0, tp_mult=0.46, tag="crsieth435s3t46")
        if cplan and csig != state.get("crsieth435s3t46_sig_ts"):
            eth_plans.append(cplan); state["crsieth435s3t46_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=4.3,
                                       sl_mult=3.0, tp_mult=0.46, tag="crsieth43s3t46")
        if cplan and csig != state.get("crsieth43s3t46_sig_ts"):
            eth_plans.append(cplan); state["crsieth43s3t46_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=1.85,
                                           sl_mult=4.0, tp_mult=0.18, tag="kelteth185")
        if kplan and ksig != state.get("kelteth185_sig_ts"):
            eth_plans.append(kplan); state["kelteth185_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=1.825,
                                           sl_mult=4.0, tp_mult=0.185, tag="kelteth1825")
        if kplan and ksig != state.get("kelteth1825_sig_ts"):
            eth_plans.append(kplan); state["kelteth1825_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        cplan, cnote, csig = plan_crsi(eh1, prices["ETH"], lo=4.25,
                                       sl_mult=3.0, tp_mult=0.46, tag="crsieth425s3t46")
        if cplan and csig != state.get("crsieth425s3t46_sig_ts"):
            eth_plans.append(cplan); state["crsieth425s3t46_sig_ts"] = csig
            report.append(f"ETH {cnote}")
        elif cplan:
            _log_blocked("global", "ETH", cplan, prices["ETH"], "dedupe_consumed", csig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.32, tag="kelteth22t32")
        if kplan and ksig != state.get("kelteth22t32_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t32_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.315, tag="kelteth22t315")
        if kplan and ksig != state.get("kelteth22t315_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t315_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.3175, tag="kelteth22t3175")
        if kplan and ksig != state.get("kelteth22t3175_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t3175_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.31625, tag="kelteth22t31625")
        if kplan and ksig != state.get("kelteth22t31625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t31625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.31125, tag="kelteth22t31125")
        if kplan and ksig != state.get("kelteth22t31125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t31125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.310625, tag="kelteth22t310625")
        if kplan and ksig != state.get("kelteth22t310625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t310625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.311875, tag="kelteth22t311875")
        if kplan and ksig != state.get("kelteth22t311875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t311875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.313125, tag="kelteth22t313125")
        if kplan and ksig != state.get("kelteth22t313125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t313125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.3115625, tag="kelteth22t3115625")
        if kplan and ksig != state.get("kelteth22t3115625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t3115625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.3121875, tag="kelteth22t3121875")
        if kplan and ksig != state.get("kelteth22t3121875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t3121875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.3109375, tag="kelteth22t3109375")
        if kplan and ksig != state.get("kelteth22t3109375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t3109375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.3103125, tag="kelteth22t3103125")
        if kplan and ksig != state.get("kelteth22t3103125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t3103125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.309375, tag="kelteth22t309375")
        if kplan and ksig != state.get("kelteth22t309375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t309375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.3075, tag="kelteth22t3075")
        if kplan and ksig != state.get("kelteth22t3075_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t3075_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.30625, tag="kelteth22t30625")
        if kplan and ksig != state.get("kelteth22t30625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t30625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.305, tag="kelteth22t305")
        if kplan and ksig != state.get("kelteth22t305_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t305_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.30375, tag="kelteth22t30375")
        if kplan and ksig != state.get("kelteth22t30375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t30375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.3025, tag="kelteth22t3025")
        if kplan and ksig != state.get("kelteth22t3025_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t3025_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.30125, tag="kelteth22t30125")
        if kplan and ksig != state.get("kelteth22t30125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t30125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.30, tag="kelteth22t30")
        if kplan and ksig != state.get("kelteth22t30_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t30_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.29875, tag="kelteth22t29875")
        if kplan and ksig != state.get("kelteth22t29875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t29875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2975, tag="kelteth22t2975")
        if kplan and ksig != state.get("kelteth22t2975_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2975_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.29625, tag="kelteth22t29625")
        if kplan and ksig != state.get("kelteth22t29625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t29625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.295, tag="kelteth22t295")
        if kplan and ksig != state.get("kelteth22t295_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t295_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.29375, tag="kelteth22t29375")
        if kplan and ksig != state.get("kelteth22t29375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t29375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2925, tag="kelteth22t2925")
        if kplan and ksig != state.get("kelteth22t2925_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2925_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.29125, tag="kelteth22t29125")
        if kplan and ksig != state.get("kelteth22t29125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t29125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.29, tag="kelteth22t29")
        if kplan and ksig != state.get("kelteth22t29_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t29_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.28875, tag="kelteth22t28875")
        if kplan and ksig != state.get("kelteth22t28875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t28875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2875, tag="kelteth22t2875")
        if kplan and ksig != state.get("kelteth22t2875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.28625, tag="kelteth22t28625")
        if kplan and ksig != state.get("kelteth22t28625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t28625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.285, tag="kelteth22t285")
        if kplan and ksig != state.get("kelteth22t285_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t285_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.28375, tag="kelteth22t28375")
        if kplan and ksig != state.get("kelteth22t28375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t28375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2825, tag="kelteth22t2825")
        if kplan and ksig != state.get("kelteth22t2825_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2825_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.28125, tag="kelteth22t28125")
        if kplan and ksig != state.get("kelteth22t28125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t28125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.28, tag="kelteth22t28")
        if kplan and ksig != state.get("kelteth22t28_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t28_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.27875, tag="kelteth22t27875")
        if kplan and ksig != state.get("kelteth22t27875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t27875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2775, tag="kelteth22t2775")
        if kplan and ksig != state.get("kelteth22t2775_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2775_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.27625, tag="kelteth22t27625")
        if kplan and ksig != state.get("kelteth22t27625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t27625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.275, tag="kelteth22t275")
        if kplan and ksig != state.get("kelteth22t275_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t275_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.27375, tag="kelteth22t27375")
        if kplan and ksig != state.get("kelteth22t27375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t27375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2725, tag="kelteth22t2725")
        if kplan and ksig != state.get("kelteth22t2725_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2725_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.27125, tag="kelteth22t27125")
        if kplan and ksig != state.get("kelteth22t27125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t27125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.27, tag="kelteth22t27")
        if kplan and ksig != state.get("kelteth22t27_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t27_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.26875, tag="kelteth22t26875")
        if kplan and ksig != state.get("kelteth22t26875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t26875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2675, tag="kelteth22t2675")
        if kplan and ksig != state.get("kelteth22t2675_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2675_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.26625, tag="kelteth22t26625")
        if kplan and ksig != state.get("kelteth22t26625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t26625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.265, tag="kelteth22t265")
        if kplan and ksig != state.get("kelteth22t265_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t265_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.26375, tag="kelteth22t26375")
        if kplan and ksig != state.get("kelteth22t26375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t26375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2625, tag="kelteth22t2625")
        if kplan and ksig != state.get("kelteth22t2625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.26125, tag="kelteth22t26125")
        if kplan and ksig != state.get("kelteth22t26125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t26125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.26, tag="kelteth22t26")
        if kplan and ksig != state.get("kelteth22t26_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t26_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.25875, tag="kelteth22t25875")
        if kplan and ksig != state.get("kelteth22t25875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t25875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2575, tag="kelteth22t2575")
        if kplan and ksig != state.get("kelteth22t2575_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2575_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.25625, tag="kelteth22t25625")
        if kplan and ksig != state.get("kelteth22t25625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t25625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.255, tag="kelteth22t255")
        if kplan and ksig != state.get("kelteth22t255_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t255_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.25375, tag="kelteth22t25375")
        if kplan and ksig != state.get("kelteth22t25375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t25375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2525, tag="kelteth22t2525")
        if kplan and ksig != state.get("kelteth22t2525_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2525_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.25125, tag="kelteth22t25125")
        if kplan and ksig != state.get("kelteth22t25125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t25125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.25, tag="kelteth22t25")
        if kplan and ksig != state.get("kelteth22t25_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t25_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.24875, tag="kelteth22t24875")
        if kplan and ksig != state.get("kelteth22t24875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t24875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2475, tag="kelteth22t2475")
        if kplan and ksig != state.get("kelteth22t2475_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2475_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.24625, tag="kelteth22t24625")
        if kplan and ksig != state.get("kelteth22t24625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t24625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.245, tag="kelteth22t245")
        if kplan and ksig != state.get("kelteth22t245_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t245_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.24375, tag="kelteth22t24375")
        if kplan and ksig != state.get("kelteth22t24375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t24375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2425, tag="kelteth22t2425")
        if kplan and ksig != state.get("kelteth22t2425_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2425_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.24125, tag="kelteth22t24125")
        if kplan and ksig != state.get("kelteth22t24125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t24125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.24, tag="kelteth22t24")
        if kplan and ksig != state.get("kelteth22t24_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t24_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.23875, tag="kelteth22t23875")
        if kplan and ksig != state.get("kelteth22t23875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t23875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2375, tag="kelteth22t2375")
        if kplan and ksig != state.get("kelteth22t2375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.23625, tag="kelteth22t23625")
        if kplan and ksig != state.get("kelteth22t23625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t23625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.235, tag="kelteth22t235")
        if kplan and ksig != state.get("kelteth22t235_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t235_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.23375, tag="kelteth22t23375")
        if kplan and ksig != state.get("kelteth22t23375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t23375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2325, tag="kelteth22t2325")
        if kplan and ksig != state.get("kelteth22t2325_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2325_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.23125, tag="kelteth22t23125")
        if kplan and ksig != state.get("kelteth22t23125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t23125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.23, tag="kelteth22t23")
        if kplan and ksig != state.get("kelteth22t23_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t23_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.22875, tag="kelteth22t22875")
        if kplan and ksig != state.get("kelteth22t22875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t22875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2275, tag="kelteth22t2275")
        if kplan and ksig != state.get("kelteth22t2275_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2275_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.22625, tag="kelteth22t22625")
        if kplan and ksig != state.get("kelteth22t22625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t22625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.225, tag="kelteth22t225")
        if kplan and ksig != state.get("kelteth22t225_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t225_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.22375, tag="kelteth22t22375")
        if kplan and ksig != state.get("kelteth22t22375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t22375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2225, tag="kelteth22t2225")
        if kplan and ksig != state.get("kelteth22t2225_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2225_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.22125, tag="kelteth22t22125")
        if kplan and ksig != state.get("kelteth22t22125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t22125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.22, tag="kelteth22t22")
        if kplan and ksig != state.get("kelteth22t22_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t22_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.21875, tag="kelteth22t21875")
        if kplan and ksig != state.get("kelteth22t21875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t21875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2175, tag="kelteth22t2175")
        if kplan and ksig != state.get("kelteth22t2175_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2175_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.21625, tag="kelteth22t21625")
        if kplan and ksig != state.get("kelteth22t21625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t21625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.215, tag="kelteth22t215")
        if kplan and ksig != state.get("kelteth22t215_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t215_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.21375, tag="kelteth22t21375")
        if kplan and ksig != state.get("kelteth22t21375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t21375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2125, tag="kelteth22t2125")
        if kplan and ksig != state.get("kelteth22t2125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.21125, tag="kelteth22t21125")
        if kplan and ksig != state.get("kelteth22t21125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t21125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.21, tag="kelteth22t21")
        if kplan and ksig != state.get("kelteth22t21_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t21_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.20875, tag="kelteth22t20875")
        if kplan and ksig != state.get("kelteth22t20875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t20875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2075, tag="kelteth22t2075")
        if kplan and ksig != state.get("kelteth22t2075_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2075_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.20625, tag="kelteth22t20625")
        if kplan and ksig != state.get("kelteth22t20625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t20625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.205, tag="kelteth22t205")
        if kplan and ksig != state.get("kelteth22t205_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t205_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.20375, tag="kelteth22t20375")
        if kplan and ksig != state.get("kelteth22t20375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t20375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.2025, tag="kelteth22t2025")
        if kplan and ksig != state.get("kelteth22t2025_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t2025_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.20125, tag="kelteth22t20125")
        if kplan and ksig != state.get("kelteth22t20125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t20125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.20, tag="kelteth22t20")
        if kplan and ksig != state.get("kelteth22t20_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t20_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.19875, tag="kelteth22t19875")
        if kplan and ksig != state.get("kelteth22t19875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t19875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.1975, tag="kelteth22t1975")
        if kplan and ksig != state.get("kelteth22t1975_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t1975_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.19625, tag="kelteth22t19625")
        if kplan and ksig != state.get("kelteth22t19625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t19625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.195, tag="kelteth22t195")
        if kplan and ksig != state.get("kelteth22t195_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t195_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.19375, tag="kelteth22t19375")
        if kplan and ksig != state.get("kelteth22t19375_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t19375_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.1925, tag="kelteth22t1925")
        if kplan and ksig != state.get("kelteth22t1925_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t1925_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.19125, tag="kelteth22t19125")
        if kplan and ksig != state.get("kelteth22t19125_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t19125_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.19, tag="kelteth22t19")
        if kplan and ksig != state.get("kelteth22t19_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t19_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.18875, tag="kelteth22t18875")
        if kplan and ksig != state.get("kelteth22t18875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t18875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.1875, tag="kelteth22t1875")
        if kplan and ksig != state.get("kelteth22t1875_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t1875_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        kplan, knote, ksig = plan_keltfade(eh1, prices["ETH"], k=2.2,
                                           sl_mult=4.0, tp_mult=0.18625, tag="kelteth22t18625")
        if kplan and ksig != state.get("kelteth22t18625_sig_ts"):
            eth_plans.append(kplan); state["kelteth22t18625_sig_ts"] = ksig
            report.append(f"ETH {knote}")
        elif kplan:
            _log_blocked("global", "ETH", kplan, prices["ETH"], "dedupe_consumed", ksig)
        try:
            e30 = okx_candles_ts("ETH-USDT-SWAP", "30m", 1500)
            tplan, tnote, tsig = plan_donch_trail(e30, prices["ETH"], dn=40, margin=0.0, regime=None,
                                                  sl_am=2.0, trail_am=2.5, bar_sec=1800, mh_bars=192,
                                                  tag="eth30trail", weekend_ban=False)
            if tplan and tsig != state.get("eth30trail_sig_ts"):
                eth_plans.append(tplan); state["eth30trail_sig_ts"] = tsig
                report.append(f"ETH {tnote}")
            elif tplan:
                _log_blocked("global", "ETH", tplan, prices["ETH"], "dedupe_consumed", tsig)
        except Exception as e: report.append(f"ETH 30m trail error: {e}")
        if eth_plans: plans["ETH"] = eth_plans
    except Exception as e: report.append(f"ETH BB85 error: {e}")
    try:
        sh1 = okx_candles_ts("SOL-USDT-SWAP", "1H", 1500)
        prices["SOL"] = sh1[-1][4]
        sol_plans = []
        oplan, onote, osig = plan_gold_bb(sh1, prices["SOL"], tp_mult=0.25, tag="bb85sol",
                                          bb_n=18, bb_k=1.75, sl_mult=5.0, h0=13, h1h=21, wb=False)
        if oplan and osig != state.get("bbsol_sig_ts"):
            sol_plans.append(oplan); state["bbsol_sig_ts"] = osig
            report.append(f"SOL {onote} [BB85-SOL]")
        elif oplan:
            _log_blocked("global", "SOL", oplan, prices["SOL"], "dedupe_consumed", osig)
        mplan, mnote, msig = plan_macdhist(sh1, prices["SOL"], sl_am=4.5, tp_r=2.0, tag="macdhistsol")
        if mplan and msig != state.get("macdhistsol_sig_ts"):
            sol_plans.append(mplan); state["macdhistsol_sig_ts"] = msig
            report.append(f"SOL {mnote}")
        elif mplan:
            _log_blocked("global", "SOL", mplan, prices["SOL"], "dedupe_consumed", msig)
        cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=6.0,
                                       sl_mult=6.0, tp_mult=0.25, tag="crsisol6")
        if cplan and csig != state.get("crsisol6_sig_ts"):
            sol_plans.append(cplan); state["crsisol6_sig_ts"] = csig
            report.append(f"SOL {cnote}")
        elif cplan:
            _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=5.0,
                                       sl_mult=6.0, tp_mult=0.25, tag="crsisol5")
        if cplan and csig != state.get("crsisol5_sig_ts"):
            sol_plans.append(cplan); state["crsisol5_sig_ts"] = csig
            report.append(f"SOL {cnote}")
        elif cplan:
            _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=5.0,
                                       sl_mult=6.0, tp_mult=0.2, tag="crsisol5t20")
        if cplan and csig != state.get("crsisol5t20_sig_ts"):
            sol_plans.append(cplan); state["crsisol5t20_sig_ts"] = csig
            report.append(f"SOL {cnote}")
        elif cplan:
            _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=4.0,
                                       sl_mult=6.0, tp_mult=0.25, tag="crsisol4")
        if cplan and csig != state.get("crsisol4_sig_ts"):
            sol_plans.append(cplan); state["crsisol4_sig_ts"] = csig
            report.append(f"SOL {cnote}")
        elif cplan:
            _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=4.0,
                                       sl_mult=6.0, tp_mult=0.3, tag="crsisol4t30")
        if cplan and csig != state.get("crsisol4t30_sig_ts"):
            sol_plans.append(cplan); state["crsisol4t30_sig_ts"] = csig
            report.append(f"SOL {cnote}")
        elif cplan:
            _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=3.0,
                                       sl_mult=6.0, tp_mult=0.25, tag="crsisol3")
        if cplan and csig != state.get("crsisol3_sig_ts"):
            sol_plans.append(cplan); state["crsisol3_sig_ts"] = csig
            report.append(f"SOL {cnote}")
        elif cplan:
            _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        for crtag, crtp in (("crsisol3s5t20", 0.2), ("crsisol3s5t15", 0.15), ("crsisol3s5t25", 0.25), ("crsisol3s5t35", 0.35), ("crsisol3s5t40", 0.4), ("crsisol3s5t45", 0.45), ("crsisol3s5t50", 0.5), ("crsisol3s5t55", 0.55), ("crsisol3s5t60", 0.6), ("crsisol3s5t30", 0.3)):
            cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=3.0,
                                           sl_mult=5.0, tp_mult=crtp, tag=crtag)
            if cplan and csig != state.get(f"{crtag}_sig_ts"):
                sol_plans.append(cplan); state[f"{crtag}_sig_ts"] = csig
                report.append(f"SOL {cnote}")
            elif cplan:
                _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=3.5,
                                       sl_mult=6.0, tp_mult=0.2, tag="crsisol35s6t20")
        if cplan and csig != state.get("crsisol35s6t20_sig_ts"):
            sol_plans.append(cplan); state["crsisol35s6t20_sig_ts"] = csig
            report.append(f"SOL {cnote}")
        elif cplan:
            _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=4.0,
                                       sl_mult=6.0, tp_mult=0.2, tag="crsisol4s6t20")
        if cplan and csig != state.get("crsisol4s6t20_sig_ts"):
            sol_plans.append(cplan); state["crsisol4s6t20_sig_ts"] = csig
            report.append(f"SOL {cnote}")
        elif cplan:
            _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(sh1, prices["SOL"], lo=4.0,
                                       sl_mult=6.0, tp_mult=0.22, tag="crsisol4s6t22")
        if cplan and csig != state.get("crsisol4s6t22_sig_ts"):
            sol_plans.append(cplan); state["crsisol4s6t22_sig_ts"] = csig
            report.append(f"SOL {cnote}")
        elif cplan:
            _log_blocked("global", "SOL", cplan, prices["SOL"], "dedupe_consumed", csig)
        try:
            s30 = okx_candles_ts("SOL-USDT-SWAP", "30m", 2500)
            prices["SOL"] = s30[-1][4]
            b30plan, b30note, b30sig = plan_gold_bb(s30, prices["SOL"], tp_mult=0.25, tag="bb30sol",
                                                    bb_n=18, bb_k=2.0, sl_mult=4.0, h0=10, h1h=22, wb=False)
            if b30plan and b30sig != state.get("bb30sol_sig_ts"):
                sol_plans.append(b30plan); state["bb30sol_sig_ts"] = b30sig
                report.append(f"SOL {b30note} [BB30m]")
            elif b30plan:
                _log_blocked("global", "SOL", b30plan, prices["SOL"], "dedupe_consumed", b30sig)
            tplan, tnote, tsig = plan_donch_trail(s30, prices["SOL"], dn=55, margin=0.5, regime="B",
                                                  sl_am=2.0, trail_am=3.0, bar_sec=1800, mh_bars=192,
                                                  tag="sol30trail", weekend_ban=False)
            if tplan and tsig != state.get("sol30trail_sig_ts"):
                sol_plans.append(tplan); state["sol30trail_sig_ts"] = tsig
                report.append(f"SOL {tnote}")
            elif tplan:
                _log_blocked("global", "SOL", tplan, prices["SOL"], "dedupe_consumed", tsig)
        except Exception as e: report.append(f"SOL 30m error: {e}")
        if sol_plans: plans["SOL"] = sol_plans
    except Exception as e: report.append(f"SOL BB85 error: {e}")
    try:
        ah1 = okx_candles_ts("AVAX-USDT-SWAP", "1H", 1500)
        prices["AVAX"] = ah1[-1][4]
        avax_plans = []
        aplan, anote, asig = plan_gold_bb(ah1, prices["AVAX"], tp_mult=0.25, tag="bb85avax",
                                          bb_n=18, bb_k=1.75, sl_mult=4.0, h0=7, h1h=11,
                                          win2=(13, 21), wb=False)
        if aplan and asig != state.get("bbavax_sig_ts"):
            avax_plans.append(aplan); state["bbavax_sig_ts"] = asig
            report.append(f"AVAX {anote} [BB85-AVAX]")
        elif aplan:
            _log_blocked("global", "AVAX", aplan, prices["AVAX"], "dedupe_consumed", asig)
        rplan, rnote, rsig = plan_rsirev(ah1, prices["AVAX"], rsi_p=5, lo=20, hi=80,
                                         sl_mult=4.0, tp_mult=0.25, tag="rsirevavax")
        if rplan and rsig != state.get("rsirevavax_sig_ts"):
            avax_plans.append(rplan); state["rsirevavax_sig_ts"] = rsig
            report.append(f"AVAX {rnote}")
        elif rplan:
            _log_blocked("global", "AVAX", rplan, prices["AVAX"], "dedupe_consumed", rsig)
        for r4tag, r4sl, r4tp in (("rsirevavax4104", 4.0, 0.2),
                                  ("rsirevavax4104t25", 4.0, 0.25),
                                  ("rsirevavax4105", 5.0, 0.2)):
            qplan, qnote, qsig = plan_rsirev(ah1, prices["AVAX"], rsi_p=4, lo=10, hi=90,
                                             sl_mult=r4sl, tp_mult=r4tp, tag=r4tag)
            if qplan and qsig != state.get(f"{r4tag}_sig_ts"):
                avax_plans.append(qplan); state[f"{r4tag}_sig_ts"] = qsig
                report.append(f"AVAX {qnote}")
            elif qplan:
                _log_blocked("global", "AVAX", qplan, prices["AVAX"], "dedupe_consumed", qsig)
        kplan, knote, ksig = plan_keltfade(ah1, prices["AVAX"], k=2.0,
                                           sl_mult=4.0, tp_mult=0.2, tag="keltavax20")
        if kplan and ksig != state.get("keltavax20_sig_ts"):
            avax_plans.append(kplan); state["keltavax20_sig_ts"] = ksig
            report.append(f"AVAX {knote}")
        elif kplan:
            _log_blocked("global", "AVAX", kplan, prices["AVAX"], "dedupe_consumed", ksig)
        cplan, cnote, csig = plan_crsi(ah1, prices["AVAX"], lo=5.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsiavax5")
        if cplan and csig != state.get("crsiavax5_sig_ts"):
            avax_plans.append(cplan); state["crsiavax5_sig_ts"] = csig
            report.append(f"AVAX {cnote}")
        elif cplan:
            _log_blocked("global", "AVAX", cplan, prices["AVAX"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(ah1, prices["AVAX"], lo=5.0,
                                       sl_mult=5.0, tp_mult=0.2, tag="crsiavax5t20")
        if cplan and csig != state.get("crsiavax5t20_sig_ts"):
            avax_plans.append(cplan); state["crsiavax5t20_sig_ts"] = csig
            report.append(f"AVAX {cnote}")
        elif cplan:
            _log_blocked("global", "AVAX", cplan, prices["AVAX"], "dedupe_consumed", csig)
        try:
            a30 = okx_candles_ts("AVAX-USDT-SWAP", "30m", 1500)
            tplan, tnote, tsig = plan_donch_trail(a30, prices["AVAX"], dn=40, margin=0.5, regime=None,
                                                  sl_am=2.5, trail_am=2.5, bar_sec=1800, mh_bars=192,
                                                  tag="avax30trail", weekend_ban=False)
            if tplan and tsig != state.get("avax30trail_sig_ts"):
                avax_plans.append(tplan); state["avax30trail_sig_ts"] = tsig
                report.append(f"AVAX {tnote}")
            elif tplan:
                _log_blocked("global", "AVAX", tplan, prices["AVAX"], "dedupe_consumed", tsig)
        except Exception as e: report.append(f"AVAX 30m trail error: {e}")
        if avax_plans: plans["AVAX"] = avax_plans
    except Exception as e: report.append(f"AVAX data error: {e}")
    try:
        xh1r = okx_candles_ts("XRP-USDT-SWAP", "1H", 1500)
        prices["XRP"] = xh1r[-1][4]
        xrp_plans = []
        vplan, vnote, vsig = plan_volbreak(xh1r, prices["XRP"], dn=20, gate="none",
                                           sl_am=4.0, tp_r=3.0, tag="vb1xrp", weekend_ban=False)
        if vplan and vsig != state.get("vb1xrp_sig_ts"):
            xrp_plans.append(vplan); state["vb1xrp_sig_ts"] = vsig
            report.append(f"XRP {vnote}")
        elif vplan:
            _log_blocked("global", "XRP", vplan, prices["XRP"], "dedupe_consumed", vsig)
        try:
            xm15 = okx_candles_ts("XRP-USDT-SWAP", "15m", 1500)
            prices["XRP"] = xm15[-1][4]
            for xtag, xsl, xtp in (("rsirevxrp15s6", 6.0, 0.2), ("rsirevxrp15s5t25", 5.0, 0.25),
                                   ("rsirevxrp15s5", 5.0, 0.2), ("rsirevxrp15s4", 4.0, 0.2)):
                xplan, xnote, xsig = plan_rsirev(xm15, prices["XRP"], rsi_p=5, lo=10, hi=90,
                                                 sl_mult=xsl, tp_mult=xtp, tag=xtag, mh_sec=480 * 900)
                if xplan and xsig != state.get(f"{xtag}_sig_ts"):
                    xrp_plans.append(xplan); state[f"{xtag}_sig_ts"] = xsig
                    report.append(f"XRP {xnote}")
                elif xplan:
                    _log_blocked("global", "XRP", xplan, prices["XRP"], "dedupe_consumed", xsig)
        except Exception as e: report.append(f"XRP 15m rsirev error: {e}")
        if xrp_plans: plans["XRP"] = xrp_plans
    except Exception as e: report.append(f"XRP volbreak error: {e}")
    try:
        d30 = okx_candles_ts("DOGE-USDT-SWAP", "30m", 1500)
        prices["DOGE"] = d30[-1][4]
        tplan, tnote, tsig = plan_donch_trail(d30, prices["DOGE"], dn=20, margin=0.5, regime=None,
                                              sl_am=2.5, trail_am=2.5, bar_sec=1800, mh_bars=192,
                                              tag="doge30trail", weekend_ban=False)
        if tplan and tsig != state.get("doge30trail_sig_ts"):
            plans["DOGE"] = [tplan]; state["doge30trail_sig_ts"] = tsig
            report.append(f"DOGE {tnote}")
        elif tplan:
            _log_blocked("global", "DOGE", tplan, prices["DOGE"], "dedupe_consumed", tsig)
        dh1 = okx_candles_ts("DOGE-USDT-SWAP", "1H", 1500)
        cplan, cnote, csig = plan_crsi(dh1, prices["DOGE"], lo=4.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsidoge4")
        if cplan and csig != state.get("crsidoge4_sig_ts"):
            cur = plans.get("DOGE")
            plans["DOGE"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [cplan]
            state["crsidoge4_sig_ts"] = csig
            report.append(f"DOGE {cnote}")
        elif cplan:
            _log_blocked("global", "DOGE", cplan, prices["DOGE"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(dh1, prices["DOGE"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsidoge3")
        if cplan and csig != state.get("crsidoge3_sig_ts"):
            cur = plans.get("DOGE")
            plans["DOGE"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [cplan]
            state["crsidoge3_sig_ts"] = csig
            report.append(f"DOGE {cnote}")
        elif cplan:
            _log_blocked("global", "DOGE", cplan, prices["DOGE"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(dh1, prices["DOGE"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.2, tag="crsidoge3t20")
        if cplan and csig != state.get("crsidoge3t20_sig_ts"):
            cur = plans.get("DOGE")
            plans["DOGE"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [cplan]
            state["crsidoge3t20_sig_ts"] = csig
            report.append(f"DOGE {cnote}")
        elif cplan:
            _log_blocked("global", "DOGE", cplan, prices["DOGE"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(dh1, prices["DOGE"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.65, tag="crsidoge3t65")
        if cplan and csig != state.get("crsidoge3t65_sig_ts"):
            cur = plans.get("DOGE")
            plans["DOGE"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [cplan]
            state["crsidoge3t65_sig_ts"] = csig
            report.append(f"DOGE {cnote}")
        elif cplan:
            _log_blocked("global", "DOGE", cplan, prices["DOGE"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(dh1, prices["DOGE"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.75, tag="crsidoge3t75")
        if cplan and csig != state.get("crsidoge3t75_sig_ts"):
            cur = plans.get("DOGE")
            plans["DOGE"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [cplan]
            state["crsidoge3t75_sig_ts"] = csig
            report.append(f"DOGE {cnote}")
        elif cplan:
            _log_blocked("global", "DOGE", cplan, prices["DOGE"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(dh1, prices["DOGE"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.8, tag="crsidoge3t80")
        if cplan and csig != state.get("crsidoge3t80_sig_ts"):
            cur = plans.get("DOGE")
            plans["DOGE"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [cplan]
            state["crsidoge3t80_sig_ts"] = csig
            report.append(f"DOGE {cnote}")
        elif cplan:
            _log_blocked("global", "DOGE", cplan, prices["DOGE"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(dh1, prices["DOGE"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.85, tag="crsidoge3t85")
        if cplan and csig != state.get("crsidoge3t85_sig_ts"):
            cur = plans.get("DOGE")
            plans["DOGE"] = (cur if isinstance(cur, list) else [cur] if cur else []) + [cplan]
            state["crsidoge3t85_sig_ts"] = csig
            report.append(f"DOGE {cnote}")
        elif cplan:
            _log_blocked("global", "DOGE", cplan, prices["DOGE"], "dedupe_consumed", csig)
    except Exception as e: report.append(f"DOGE 30m trail error: {e}")
    try:
        nh1 = okx_candles_ts("BNB-USDT-SWAP", "1H", 1500)
        prices["BNB"] = nh1[-1][4]
        nplan, nnote, nsig = plan_gold_bb(nh1, prices["BNB"], tp_mult=0.2, tag="bb85bnb",
                                          bb_n=18, bb_k=2.0, sl_mult=5.0, h0=13, h1h=21, wb=False)
        if nplan and nsig != state.get("bb85bnb_sig_ts"):
            plans["BNB"] = [nplan]; state["bb85bnb_sig_ts"] = nsig
            report.append(f"BNB {nnote} [BB85-BNB]")
        elif nplan:
            _log_blocked("global", "BNB", nplan, prices["BNB"], "dedupe_consumed", nsig)
    except Exception as e: report.append(f"BNB data error: {e}")
    try:
        kh1 = okx_candles_ts("LINK-USDT-SWAP", "1H", 1500)
        prices["LINK"] = kh1[-1][4]
        link_plans = []
        for ktag, kp, klo, khi, ksl, ktp in (("rsirevlink310", 3, 10, 90, 4.0, 0.2),
                                             ("rsirevlink520", 5, 20, 80, 4.0, 0.2),
                                             ("rsirevlink415", 4, 15, 85, 4.0, 0.2),
                                             ("rsirevlink5154", 5, 15, 85, 4.0, 0.2),
                                             ("rsirevlink5155", 5, 15, 85, 5.0, 0.2)):
            kplan, knote, ksig = plan_rsirev(kh1, prices["LINK"], rsi_p=kp, lo=klo, hi=khi,
                                             sl_mult=ksl, tp_mult=ktp, tag=ktag)
            if kplan and ksig != state.get(f"{ktag}_sig_ts"):
                link_plans.append(kplan); state[f"{ktag}_sig_ts"] = ksig
                report.append(f"LINK {knote}")
            elif kplan:
                _log_blocked("global", "LINK", kplan, prices["LINK"], "dedupe_consumed", ksig)
        cplan, cnote, csig = plan_crsi(kh1, prices["LINK"], lo=6.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsilink6")
        if cplan and csig != state.get("crsilink6_sig_ts"):
            link_plans.append(cplan); state["crsilink6_sig_ts"] = csig
            report.append(f"LINK {cnote}")
        elif cplan:
            _log_blocked("global", "LINK", cplan, prices["LINK"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(kh1, prices["LINK"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsilink3")
        if cplan and csig != state.get("crsilink3_sig_ts"):
            link_plans.append(cplan); state["crsilink3_sig_ts"] = csig
            report.append(f"LINK {cnote}")
        elif cplan:
            _log_blocked("global", "LINK", cplan, prices["LINK"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(kh1, prices["LINK"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.2, tag="crsilink3t20")
        if cplan and csig != state.get("crsilink3t20_sig_ts"):
            link_plans.append(cplan); state["crsilink3t20_sig_ts"] = csig
            report.append(f"LINK {cnote}")
        elif cplan:
            _log_blocked("global", "LINK", cplan, prices["LINK"], "dedupe_consumed", csig)
        if link_plans: plans["LINK"] = link_plans
    except Exception as e: report.append(f"LINK data error: {e}")
    try:
        lh1 = okx_candles_ts("LTC-USDT-SWAP", "1H", 1500)
        prices["LTC"] = lh1[-1][4]
        ltc_plans = []
        lplan, lnote, lsig = plan_rsirev(lh1, prices["LTC"], rsi_p=4, lo=10, hi=90,
                                         sl_mult=5.0, tp_mult=0.2, tag="rsirevltc410")
        if lplan and lsig != state.get("rsirevltc410_sig_ts"):
            ltc_plans.append(lplan); state["rsirevltc410_sig_ts"] = lsig
            report.append(f"LTC {lnote}")
        elif lplan:
            _log_blocked("global", "LTC", lplan, prices["LTC"], "dedupe_consumed", lsig)
        cplan, cnote, csig = plan_crsi(lh1, prices["LTC"], lo=8.0,
                                       sl_mult=5.0, tp_mult=0.2, tag="crsiltc8")
        if cplan and csig != state.get("crsiltc8_sig_ts"):
            ltc_plans.append(cplan); state["crsiltc8_sig_ts"] = csig
            report.append(f"LTC {cnote}")
        elif cplan:
            _log_blocked("global", "LTC", cplan, prices["LTC"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(lh1, prices["LTC"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsiltc3")
        if cplan and csig != state.get("crsiltc3_sig_ts"):
            ltc_plans.append(cplan); state["crsiltc3_sig_ts"] = csig
            report.append(f"LTC {cnote}")
        elif cplan:
            _log_blocked("global", "LTC", cplan, prices["LTC"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(lh1, prices["LTC"], lo=3.5,
                                       sl_mult=3.0, tp_mult=0.56, tag="crsiltc35s3t56")
        if cplan and csig != state.get("crsiltc35s3t56_sig_ts"):
            ltc_plans.append(cplan); state["crsiltc35s3t56_sig_ts"] = csig
            report.append(f"LTC {cnote}")
        elif cplan:
            _log_blocked("global", "LTC", cplan, prices["LTC"], "dedupe_consumed", csig)
        if ltc_plans: plans["LTC"] = ltc_plans
    except Exception as e: report.append(f"LTC data error: {e}")
    try:
        ah1a = okx_candles_ts("ADA-USDT-SWAP", "1H", 1500)
        prices["ADA"] = ah1a[-1][4]
        ada_plans = []
        aplan, anote, asig = plan_gold_bb(ah1a, prices["ADA"], tp_mult=0.2, tag="bb85ada",
                                          bb_n=24, bb_k=2.0, sl_mult=5.0, h0=10, h1h=22, wb=False)
        if aplan and asig != state.get("bb85ada_sig_ts"):
            ada_plans.append(aplan); state["bb85ada_sig_ts"] = asig
            report.append(f"ADA {anote} [BB85-ADA]")
        elif aplan:
            _log_blocked("global", "ADA", aplan, prices["ADA"], "dedupe_consumed", asig)
        rplan, rnote, rsig = plan_rsirev(ah1a, prices["ADA"], rsi_p=4, lo=10, hi=90,
                                         sl_mult=5.0, tp_mult=0.2, tag="rsirevada410")
        if rplan and rsig != state.get("rsirevada410_sig_ts"):
            ada_plans.append(rplan); state["rsirevada410_sig_ts"] = rsig
            report.append(f"ADA {rnote}")
        elif rplan:
            _log_blocked("global", "ADA", rplan, prices["ADA"], "dedupe_consumed", rsig)
        cplan, cnote, csig = plan_crsi(ah1a, prices["ADA"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.15, tag="crsiada3")
        if cplan and csig != state.get("crsiada3_sig_ts"):
            ada_plans.append(cplan); state["crsiada3_sig_ts"] = csig
            report.append(f"ADA {cnote}")
        elif cplan:
            _log_blocked("global", "ADA", cplan, prices["ADA"], "dedupe_consumed", csig)
        cplan, cnote, csig = plan_crsi(ah1a, prices["ADA"], lo=3.0,
                                       sl_mult=5.0, tp_mult=0.25, tag="crsiada3t25")
        if cplan and csig != state.get("crsiada3t25_sig_ts"):
            ada_plans.append(cplan); state["crsiada3t25_sig_ts"] = csig
            report.append(f"ADA {cnote}")
        elif cplan:
            _log_blocked("global", "ADA", cplan, prices["ADA"], "dedupe_consumed", csig)
        if ada_plans: plans["ADA"] = ada_plans
    except Exception as e: report.append(f"ADA data error: {e}")
    # prices for any other symbols with open positions (e.g. the basket50 book)
    open_syms_all = {p["symbol"] for a in state["accounts"].values() for p in a["positions"]}
    for sym in open_syms_all:
        if sym not in prices:
            try:
                cs = okx_candles(f"{sym}-USDT-SWAP", "15m", 5)
                prices[sym] = cs[-1][3]
            except Exception: pass
    for name, acct in state["accounts"].items():
        if acct["day"] != today:
            acct["day"] = today; acct["day_start_equity"] = acct["equity"]
        day_pct = (acct["equity"] - acct["day_start_equity"]) / acct["day_start_equity"] * 100.0
        for msg in manage(acct, prices, now_ts, name):
            report.append(f"    [{name}] {msg}")
        report.append(f"--- account {name}: equity ${acct['equity']:.2f} (start ${acct['start']:.2f}) day {day_pct:+.2f}% trades {acct.get('trades',0)} wins {acct.get('wins',0)} open {len(acct['positions'])}")
        if day_pct <= -3.0:
            _log_plans_blocked(name, plans, prices, "daily_halt")
            report.append("    DAILY HALT (-3%)"); continue
        strat_open = sum(1 for p in acct["positions"] if not p["tag"].startswith("basket"))
        if strat_open >= 6:
            _log_plans_blocked(name, plans, prices, "cap")
            report.append("    max 6 strategy positions open — skip"); continue
        risk_pct = 0.5 if name == "main" else 2.5
        lev_cap = 5 if name == "main" else 10
        open_syms = {p["symbol"] for p in acct["positions"]}
        if ENTRIES_PAUSED:
            report.append("    entries PAUSED — no profile has passed the 1-year test yet")
            continue
        def _tags(p):
            if isinstance(p, list): return [c.get("tag") for c in p if isinstance(c, dict)]
            return [p.get("tag")] if isinstance(p, dict) else []
        plans = {s: p for s, p in plans.items() if s not in PAUSED_SYMBOLS
                 or any(t in ("btcswing", "bb85btc", "bb85eth", "btc30trail", "eth30trail",
                              "rsirevbtc", "rsireveth",
                              "rsirevbqbtc4", "rsirevbqbtc5", "rsirevbqeth4",
                              "rsirevbtc4154", "rsirevbtc4104", "rsirevbtc4105",
                              "rsireveth4104", "rsireveth4104t25", "rsireveth4105") for t in _tags(p))}
        plan_items = list(plans.items())
        for _pi, (sym, plan) in enumerate(plan_items):
            if sym in open_syms:
                for _pl in (plan if isinstance(plan, list) else [plan]):
                    if isinstance(_pl, dict):
                        _log_blocked(name, sym, _pl, prices.get(sym), "symbol_open")
                continue
            price = prices[sym]
            cands = plan if isinstance(plan, list) else [plan]
            for plan in cands:
                if sym in PAUSED_SYMBOLS and plan.get("tag") not in (
                        "btcswing", "bb85btc", "bb85eth", "btc30trail", "eth30trail",
                        "rsirevbtc", "rsireveth",
                        "rsirevbqbtc4", "rsirevbqbtc5", "rsirevbqeth4",
                        "rsirevbtc4154", "rsirevbtc4104", "rsirevbtc4105",
                        "rsireveth4104", "rsireveth4104t25", "rsireveth4105"):
                    continue  # paused profiles (e.g. the old RSI book) never open
                if plan.get("tag") not in ENABLED_TAGS:
                    continue  # v23: leg gated off — B2 stack only (ENABLED_TAGS)
                _ns = NEWS.get(sym, 0)
                if (plan["side"] == "LONG" and _ns <= -3) or (plan["side"] == "SHORT" and _ns >= 3):
                    _log_blocked(name, sym, plan, price, f"news_gate_{_ns}")
                    report.append(f"    NEWS GATE skip {sym} {plan['side']} (news score {_ns})"); continue
                sl_pct = plan["sl_dist"] / price * 100.0
                gate_max = 20.0 if plan.get("tag") in ("swing15y", "btcswing") else 8.0
                if sl_pct < 0.1 or sl_pct > gate_max:
                    _log_blocked(name, sym, plan, price, "sl_gate")
                    report.append(f"    skip {sym} ({plan.get('tag', '?')}): SL {sl_pct:.2f}% out of gate"); continue
                risk_usd = acct["equity"] * risk_pct / 100.0
                if name == "main":
                    risk_usd = max(risk_usd, 15.0)  # owner order 2026-12-20: min $15 risk/position (main)
                notional = risk_usd / (sl_pct / 100.0)
                margin = notional / lev_cap
                if margin > acct["equity"] * 0.5:
                    margin = acct["equity"] * 0.5; notional = margin * lev_cap
                if notional < 5.0:
                    _log_blocked(name, sym, plan, price, "notional_min")
                    report.append(f"    skip {sym} ({plan.get('tag', '?')}): notional ${notional:.2f} < $5 min"); continue
                if plan["side"] == "LONG":
                    sl = price - plan["sl_dist"]
                    tp = price + plan["tp_dist"] if plan.get("tp_dist") else price + 100 * plan["sl_dist"]
                else:
                    sl = price + plan["sl_dist"]
                    tp = price - plan["tp_dist"] if plan.get("tp_dist") else price - 100 * plan["sl_dist"]
                acct["positions"].append({"symbol": sym, "side": plan["side"], "entry": price, "sl": sl, "tp": tp,
                                          "notional": round(notional, 2), "margin": round(margin, 2),
                                          "opened_at": now_ts, "max_hold_sec": plan["max_hold_sec"],
                                          "tag": plan.get("tag", "rsi"),
                                          "trail_dist": plan.get("trail_dist"), "best": price})
                _journal({"event": "open", "ts": now_ts, "account": name,
                          "tag": plan.get("tag", "rsi"), "symbol": sym, "side": plan["side"],
                          "entry": price, "sl": sl,
                          "tp": tp if plan.get("tp_dist") else None,
                          "notional": round(notional, 2), "risk_usd": round(risk_usd, 4),
                          "max_hold_sec": plan["max_hold_sec"]})
                report.append(f"    OPEN {sym} {plan['side']} @ {price:.4g} SL {sl:.4g} TP {tp:.4g} notional ${notional:.2f} (risk ${risk_usd:.2f})")
                open_syms.add(sym)
                for _pl in cands[cands.index(plan) + 1:]:
                    if isinstance(_pl, dict):
                        _log_blocked(name, sym, _pl, price, "symbol_open")
                break
            if sum(1 for p in acct["positions"] if not p["tag"].startswith("basket")) >= 6:
                for _s2, _p2 in plan_items[_pi + 1:]:
                    for _pl in (_p2 if isinstance(_p2, list) else [_p2]):
                        if isinstance(_pl, dict):
                            _log_blocked(name, _s2, _pl, prices.get(_s2), "cap")
                break
    with open(STATE_PATH, "w") as f: json.dump(state, f, indent=2)
    print("\n".join(report))

if __name__ == "__main__":
    main()
