# PREREG: a breakout per session (London, Tokyo) on NQ (Kami 9 Dec 2026: "a different breakout strategy for each one of them",
# "work on the breakouts then")
Registered 2026-12-09 before any run. The frozen NY box rule already failed on London (H2, -0.07R) and Tokyo (T1, +0.02R).
This round searches a FIXED grid of breakout variants per session on DEV only and tests the DEV pick once on TEST.
Prior warning: London has ~1,400 failed tests in this repo; a pass here would still need a forward record.

## Data / sessions (NQ Databento 1m, costs 1.0 pt a trade)
LDN: open 08:00 Europe/London, flat 16:30. TKY: open 09:00 Asia/Tokyo, flat 15:00. Weekdays, >= 75% of session bars.
DEV 2019-10..2022-12, TEST 2023-01..2026-09.

## Grid (72 variants per session)
- box length L: 15 / 30 / 60 min before the open (>= 0.8 x L bars)
- signal bar S: 1 / 5 / 15 min closes, first one that closes outside the box, searched until open + 60 min; entry at that close
- trend filter: on (15m SMA50 vs SMA200 must agree, else no trade that day) / off
- stop: other side of the box / box middle
- target: 2R / 3R; same-bar stop+target -> stop; else flat at the session close.

## Selection (per session, DEV only)
Eligible: >= 300 DEV trades and DEV bootstrap P(mean <= 0) <= 0.05. Pick = highest DEV mean R. None eligible -> NOT SHOWN.

## Test (per session, the pick only, one look; Bonferroni over 2 sessions)
SHOWN iff TEST mean R >= +0.10 AND TEST bootstrap P(mean <= 0) <= 0.005 AND mean R > 0 in both 2023-24 and 2025-26.
Else NOT SHOWN and it is not used in the bot. Descriptive: the DEV top 5 per session with their TEST numbers.
Script: futures/ny_box/session_breakouts.py, output SESSION_BREAKOUTS_OUTPUT.txt.
