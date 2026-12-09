# Phase 2 plan: every London breakout on CME futures

Written and hashed before any run of the phase 2 code. Nothing below is changed after results are seen; any change
is an appended, dated amendment.

## Question
Is there any breakout of the London session (08:00 London) on NQ, ES, GC or SI that is profitable after costs on
data it was not chosen on?

## Data, costs, split
- CME 1-minute bars (Databento continuous front month), same files and costs as phase 1 (`src/breakout/specs.py`):
  NQ 1.0 pt, ES 0.75 pt, GC 0.32 pt, SI 0.008 per round trip, charged on every trade.
- All times Europe/London. Session day = a weekday with at least 75% of the 08:00-16:30 minutes present.
  Every trade is flat at 16:30 London at the 16:29 bar's close.
- DEV = days up to 2022-12-31. TEST = 2023-01-01 onward, halves 2023-24 and 2025-26.
- ATR = mean 08:00-16:30 range of the previous 14 session days (no ATR, no ATR-based trade).

## Signals (34). Each gives at most one trade a day: the first trigger in its window.
Triggers: `c5` = first 5-minute close outside the level (enter at that close); `stp` = stop order, first 1-minute
bar whose high/low touches the level (enter at the level; that bar's own stop touch counts as a loss).
1. ORB n = 5, 15, 30, 60 min from 08:00; window to 11:00; c5 and stp (8).
2. PRE box 07:00-08:00 and 07:30-08:00; window 08:00-11:00; c5 and stp (4).
3. ASIA box 00:00-07:00; window from 07:00 or from 08:00, to 11:00; c5 and stp (4).
4. PDR: previous session's 08:00-16:30 high/low; window 08:00-12:00; c5 and stp (2).
5. DON: Donchian on 5-minute bars, close beyond the high/low of the previous N = 6, 12, 24 bars (bars from 00:00),
   first such close ending 08:05-11:00 (3).
6. VOL: session open (08:00 bar open) +/- a x ATR, a = 0.10, 0.25, 0.50; stp; window 08:00-11:00 (3).
7. FADE of ORB30, PRE60 (07:00-08:00) and ASIA (window 08:00): after the first c5 break, the first 5-minute close
   back inside the box within 30 minutes -> trade the other way at that close (3).
8. RETEST of ORB30, PRE60, ASIA: after the first c5 break, a limit at the broken edge, filled if touched within 60
   minutes, before 12:00 (3).
9. INSIDE: the first 15-minute bar from 08:00 to 10:45 that is inside the previous 15-minute bar; stp break of its
   high/low within the next 60 minutes (1).
10. SQZ: ORB30, PRE60, ASIA c5 signals, only on days whose box width is below the 33rd percentile of the previous 60
    session days' widths (3).

## Variants of each signal
- Stop `st`: structural (box other side; Donchian opposite extreme; VOL = session open; PDR = 0.5 ATR; FADE = the
  break's extreme before re-entry; RETEST = box other side; INSIDE = inside bar other side; SQZ = box other side);
  `at`: 0.3 ATR from entry.
- Target k = 0.5, 1, 2, 3 R, or `eod` (no target, flat 16:30).
- Filter: none; `tr` (15-minute SMA50 > SMA200 on 24h bars, known at entry, agrees with the side); `sc` (strong
  candle: the 5-minute trigger bar closes in the trade direction with body >= 60% of its range; c5, FADE, SQZ only).
- Stop and target touched in the same 1-minute bar = loss.

## Pass criteria (same structure as phase 1)
Stage 1 on DEV: Benjamini-Hochberg q = 0.10 over every cell's one-sided t-test P, AND DEV mean R >= +0.05, AND
>= 100 DEV trades. The DEV table is written before TEST is read.
Stage 2 on TEST, survivors only: mean R >= +0.10, one-sided P <= 0.05 / (number of survivors), positive in both
2023-24 and 2025-26, and still positive at double costs. Passing both = PASS. Everything else = NOT SHOWN.
Descriptive extras (no verdict): the best TEST cells, per-family means, DEV vs TEST rank correlation.

## Honesty note
About 3,500 cells are run. At random, roughly 175 will look good on DEV at P <= 0.05 and several will look good on
TEST. Only the two-stage rule above counts.
