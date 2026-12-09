# PREREG: optimise the NY box breakout (Kami 8 Dec 2026: "try everything to optimize the win rate and profitability")
Registered before any optimisation run. Baseline = PREREG_NY_BOX_REEL.md rules (NQ, 1 pt cost).

## Split
DEV = 2019-10-01 .. 2022-12-31 (search). TEST = 2023-01-01 .. 2026-09-25 (one look, chosen configs only).
Note: the baseline was already seen on TEST (2023-26 mean about +0.21 R); TEST is unseen for every NEW variant.

## Search grid (5,184 configs, NQ 1m, New York time, 1 pt cost, one trade a day)
- Box: 09:00-09:30 | 08:30-09:30 | 09:30-09:45 (entries from the box end).
- Entry: first 5m close outside the box | first 1m close outside. Cutoff for the signal candle's close: 10:00 | 10:30 | 11:00.
- Stop: other side of the box | box midpoint.
- Target: 1 / 1.5 / 2 / 3 / 4 R | none (hold to 16:00).  Breakeven: off | stop to entry after +1R.
- Direction filter (signal against it = no trade that day): none | 15m SMA50 vs SMA200 | prior daily close vs 20-day SMA | prior day close vs its 09:30 open.
- Box-width filter vs median of prior 20 days: all | narrow only | wide only.
Same-bar stop and target -> stop. Exit at the 15:59 close if nothing hit.

## Selection (DEV only, n_DEV >= 120)
- P1 (profit): highest DEV mean R.
- P2 (win rate): highest DEV mean R among configs with DEV win rate >= 50%.
- Also logged: DEV rank of the baseline; top 10 by DEV mean R.

## TEST bar (single look, P1 and P2 only)
A variant REPLACES the baseline only if TEST mean R >= baseline TEST mean R AND TEST bootstrap P(mean <= 0) <= 0.05.
Otherwise the baseline stays. Descriptive: ES replication of P1/P2 (0.75 pt cost).
Script ny_box_opt.py, output NY_BOX_OPT_OUTPUT.txt. No re-search after seeing TEST.
