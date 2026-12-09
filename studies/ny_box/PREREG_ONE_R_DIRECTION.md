# PREREG: NQ NY box at a 1:1 target + direction filters (Kami 9 Dec 2026: "try the same ny breakout we have but only aim for
# 1:1 target, and try to filter direction")
Registered 2026-12-09 before any run.

## Base
Frozen NQ NY box rule (box 09:00-09:30 NY, first 5m close outside by 10:30, 15m SMA50/200 agrees, stop = other side of the box,
flat 16:00) with the target at 1R instead of 3R. Same-bar stop+target -> stop. Cost 1.0 NQ point. Signals: box_limit.signals.

## Direction filters (keep the trade only if the condition AGREES with the trade side), all known at the signal time
D1 daily trend: prior 16:00 close above (long) / below (short) the SMA20 of 16:00 closes
D2 gap: 09:30 open minus prior 16:00 close has the trade's sign
D3 prior day: prior day's 09:30->16:00 move has the trade's sign
D4 VWAP: signal close above (long) / below (short) the VWAP of 1m closes since 18:00 the prior evening (equal weights, no volume)
D5 1-hour trend: 1h SMA50 vs SMA200 (last completed 1h bar) agrees
D6 ES confirms: ES's last completed 5m close before the signal is outside ES's own 09:00-09:30 box on the same side
D7 pre-open push: 09:00 open -> 09:30 close of the box has the trade's sign
D8 slow daily trend: prior 16:00 close vs SMA50 of 16:00 closes agrees

## Selection (DEV 2019-10..2022-12 only)
Eligible: keeps >= 40% of DEV trades AND DEV mean R >= base DEV mean R + 0.03. Pick = highest DEV mean R. None -> NOT SHOWN.

## Test (TEST 2023-01..2026-09, the pick, one look)
SHOWN iff TEST mean R(kept) > 0 AND >= TEST base mean R + 0.05 AND permutation P <= 0.05 (10,000 random subsets of the same
size from the TEST base trades) AND kept mean R > base in both 2023-24 and 2025-26.
Descriptive: base 1R vs 3R, every filter's DEV/TEST win rate and mean R, and ES replication of the pick.
Script: futures/ny_box/one_r_direction.py, output ONE_R_DIRECTION_OUTPUT.txt.

## Amendment 1 (2026-12-09, before any result was seen: the first run was stopped unread)
Kami: "on all symbols, then same thing but with 0.5R target", "the breaking candle always have to be strong".
- Markets: NQ, ES, GC, SI (Databento 1m, costs 1.0 / 0.75 / 0.32 / 0.008), same frozen box rule each.
- Targets: 1R (primary, as above) and 0.5R (second family, same filters, same selection and test bars, judged separately).
- New filter D9 strong breaking candle: the signal 5-minute candle closes in the trade direction (close beyond open) and its
  body is >= 60% of its high-low range.
- D6 confirmation market: NQ<->ES, GC<->SI (the paired market's last completed 5m close is outside its own box, same side).
- Selection and test are run per market and per target (4 x 2 = 8 looks); the per-look P bar becomes 0.05 / 8 = 0.00625.
