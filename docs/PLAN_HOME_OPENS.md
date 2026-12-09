# Phase 3 plan: the breakout at each market's own home open

Written and hashed before any of the data below was loaded. Changes after results are appended, dated amendments.

## Why
The only breakout that held up is the NQ box at the New York cash open (`studies/`). London and Tokyo were tested on
NQ / ES / GC / SI, US markets that are off-hours then, and failed (phase 1, phase 2, `studies/ny_box` Tokyo + session
grid). Hypothesis: a breakout works at a market's **home** open, where that market's own order flow arrives.

## Markets (1-minute bid/ask bars, broker CFD / spot, 2019-2026; each maps to a CME future)
| Session | Market | Home open (local) | Box | Flat | CME future |
|---|---|---|---|---|---|
| Tokyo | JP225 (Nikkei) | 09:00 Asia/Tokyo | 08:30-09:00 | 15:00 | NKD / NIY |
| Tokyo | USDJPY | 09:00 Asia/Tokyo | 08:30-09:00 | 15:00 | 6J |
| London | GER40 (DAX) | 09:00 Europe/Berlin | 08:30-09:00 | 17:30 | (reference only) |
| London | UK100 (FTSE) | 08:00 Europe/London | 07:30-08:00 | 16:30 | (reference only) |
| London | EURUSD | 08:00 Europe/London | 07:30-08:00 | 16:30 | 6E |
| London | GBPUSD | 08:00 Europe/London | 07:30-08:00 | 16:30 | 6B |
| London | USDJPY | 08:00 Europe/London | 07:30-08:00 | 16:30 | 6J |

## Primary rule (one per market, frozen = the NY box rule moved to the home open; no tuning)
Box = high/low of the 30 minutes before the home open (mid prices). Entry = first 5-minute close outside the box within
60 minutes of the open, if the 15-minute SMA50/200 trend (24-hour mid bars) agrees with the side. Stop = other side of
the box. Target 3R. Flat at the local flat time. One trade a day. Same-bar stop and target = loss.
Cost per trade = the larger of (median ask-bid spread at the open, in that file) and the CME equivalent
(6J/6E/6B: 1 tick + $5 fees per contract round trip, converted; NKD: 5 index points), charged in full.

## Pass bar (per market; 7 primary tests, Bonferroni)
All of: mean R >= +0.10; one-sided bootstrap P <= 0.05 / 7 = 0.0071; DEV (2019-2022) and TEST (2023-2026) both
positive; at least 5 calendar years positive; still positive at double costs. Pass = SHOWN for that market.

## Descriptive only (no verdict)
The phase 2 London grid (`src/breakout/london.py`) run at each home open, reported as phase 2 was: share of cells
positive, DEV-vs-TEST rank correlation, best cells flagged as hindsight.

## Honesty note
If none passes, the conclusion is that no session other than New York has a breakout edge in the data available here,
and no further breakout search on these markets will be run.
