# PREREG: which days is the NQ box more likely to win? (Kami 8 Dec 2026: "try to understand when a day is more likely to win")
Registered 2026-12-08 before any run. Trades = the frozen base rule (PREREG_NY_BOX_REEL.md), NQ, cost 1 pt, rebuilt with
box_limit.signals + MKT (reproduces n 884, +0.161R). DEV = trades 2019-10..2022-12, TEST = 2023-01..2026-09.

## Features (all known at the entry bar close)
F1 box width / ATR14 (daily, prior days, 09:30-16:00 range); F2 overnight range (18:00 prior day - 09:00) / ATR14;
F3 gap: (09:30 open - prior 16:00 close) in the trade's direction / ATR14; F4 prior day's return (09:30-16:00) in the trade's
direction / ATR14; F5 minutes from 09:30 to the signal; F6 break size: |signal close - broken edge| / box width;
F7 day of week; F8 daily trend agrees (prior close vs SMA20 of 16:00 closes); F9 ATR14 / its own 100-day median (volatility regime);
F10 move 09:30 -> signal in trade direction / ATR14.

## Procedure
1. DEV only: for each numeric feature, terciles by DEV cut-points; mean R per tercile; for F7 per weekday; F8 yes/no.
   Score = best-bucket-minus-worst-bucket spread, with a DEV bootstrap P for "worst bucket mean < rest".
2. Pick exactly ONE skip rule = skip the worst bucket of the feature with the lowest DEV P (ties: largest spread).
3. TEST, single look: PASS iff mean R(kept) - mean R(all) >= +0.05 AND permutation P <= 0.05 (random skips of the same count)
   AND kept R/yr >= all R/yr - 1 (the skip must not cut total profit much).
4. All other DEV/TEST bucket tables are descriptive only; no second rule is picked from TEST.
Script futures/ny_box/win_days.py, output WIN_DAYS_OUTPUT.txt.
