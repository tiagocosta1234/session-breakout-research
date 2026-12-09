# PREREG: limit-order retest entry for the NQ NY box (Kami 8 Dec 2026: "go #3")
Registered 2026-12-08 before any run. Goal: better fills on the one shown stream (PREREG_NY_BOX_REEL.md, NQ, +0.161R).
Signal is unchanged (box 09:00-09:30 NY, first 5m close outside by 10:30, 15m SMA50/200 agrees).

## Primary entry (L1)
At the signal close, place a limit at the broken box edge (long: box high; short: box low). Order lives until 12:00 NY;
not filled -> no trade. Fill only on a trade-through: a later 1m bar with low < edge - 1 tick (long) / high > edge + 1 tick
(short); NQ tick 0.25. Stop = other side of the box (risk = box width), target = 3R from the edge, flat 16:00 NY.
Conservative bar order: on the fill bar a stop touch counts, a target touch does not.
Cost 1.0 pt per trade (same as baseline; the limit saves entry slippage, so this is conservative).

## Bar (PASS iff all)
1. Total R a year (fixed $ risk per trade, so R/yr = $/yr per $1 of risk) >= baseline's, on the full sample 2019-10..2026-09.
2. Same on TEST 2023-01..2026-09 (the years the optimisation never chose on).
3. Bootstrap P(mean R <= 0) <= 0.05.
4. Slippage stress: at +0.10R extra cost per trade, R/yr >= baseline's at +0.10R.
Otherwise NOT SHOWN: entries stay market-at-close.

## Secondary (descriptive)
L2 limit at midpoint between signal close and edge; L1 with touch fill (no trade-through); L1 order to 16:00;
fill rate and the R of missed signals (adverse selection); L1 on ES / GC / SI.
Script box_limit.py, output BOX_LIMIT_OUTPUT.txt.
