# PREREG: streak / equity-curve filters on the NQ NY box rule (Kami 8 Dec 2026: "optimize the win rate and net profit
# through streaks and other conditions")
Registered 2026-12-08 before any run. Day features F1-F10 were already tested (PREREG_WIN_DAYS: NOT SHOWN); this family
(the bot's OWN past results) has never been tested.

## Data
NY_BOX_REEL_NQ_TRADES.csv (884 frozen-rule trades, 2019-10..2026-09, r = net R after 1 pt cost). Streaks and rolling
means are computed on the full SIGNAL stream (every signal, taken or skipped = shadow results), using only trades that
closed before the current day (causal).

## Fixed candidate rules (skip the trade when the condition holds)
R1 previous signal won (r > 0)          R2 previous signal lost
R3 current losing streak >= 3           R4 current losing streak >= 5
R5 mean r of last 10 signals <= 0       R6 mean r of last 10 signals > 0
R7 mean r of last 20 signals < 0        R8 previous signal same side AND lost
R9 previous signal was the previous trading day (back-to-back)
R10 current winning streak >= 2

## Selection (DEV = 2019-10..2022-12 only)
Eligible: keeps >= 50% of DEV trades AND DEV mean R >= base DEV mean R + 0.05. Pick = eligible rule with the highest DEV
mean R (ties: higher win rate). None eligible -> stop, NOT SHOWN.

## Test (TEST = 2023-01..2026-09, one look, the pick only)
SHOWN iff: TEST mean R(kept) >= TEST base mean R + 0.05 AND TEST win rate(kept) >= base win rate AND permutation P <= 0.05
(10,000 random skips of the same number of TEST trades: share with mean R >= observed) AND kept mean R > base in BOTH
2023-24 and 2025-26. Else NOT SHOWN; the live bot stays unchanged. Descriptive: all 10 rules on DEV and TEST.
Script: futures/ny_box/streaks.py, output STREAKS_OUTPUT.txt.
