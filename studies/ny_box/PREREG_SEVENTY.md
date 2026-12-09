# PREREG: search for a 70%+ win-rate cell at 1:2 RR on the NQ box (Kami 8 Dec 2026: "get the strategy to reproduce 70%+ win rate at 1:2RR")
Registered 2026-12-08 before any run. Trades: base entries/stop (PREREG_NY_BOX_REEL.md), target 2R, cost 1 pt + 0.05R; win = R > 0.
Conditions: features F1..F10 of WIN_DAYS_FEATURES.csv (PREREG_WIN_DAYS.md), each split in DEV terciles (F7 by weekday, F8 yes/no)
-> single conditions and all pairs of conditions on different features.
DEV 2019-10..2022-12: keep cells with n >= 25 and DEV win rate >= 70%. TEST 2023-01..2026-09 (never used for selection), single look:
a cell PASSES iff TEST n >= 15 AND TEST win rate >= 70% AND TEST mean R > 0 AND binomial P(win rate >= observed | p = 0.40, the
unfiltered 2R rate) <= 0.05 / (number of DEV survivors). Any pass goes to the forward log before the bot; none -> question closed for this setup.
Script futures/ny_box/seventy.py, output SEVENTY_OUTPUT.txt.
