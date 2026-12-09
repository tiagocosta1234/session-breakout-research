# PREREG: trade management for the NQ box - higher win rate without losing net R (registered 8 Dec 2026)
Registered 2026-12-08 before any run. Entries unchanged (base rule, PREREG_NY_BOX_REEL.md). Never tested before here:
partial exits and trailing (the 5,184 search had targets, BE and stops only).
- M1: 50% off at +1R, stop on the rest to entry, rest targets 3R (or 16:00).
- M2: 50% off at +1.5R, stop on the rest to entry, rest targets 3R.
- M3: no partial; once +1R is reached, trail the stop 1R behind the best close since entry (updated at bar close), 3R target kept.
Bar order: conservative (same bar stop+target/partial -> stop; a partial or trail move starts working from the next bar).
Costs: NQ 1.0 pt for M3; 1.25 pt for M1/M2 (extra exit). R = net points / initial risk.
## Selection and bar
DEV 2019-10..2022-12 picks the M with the highest DEV total R among those with DEV win rate >= base + 5 points.
TEST 2023-01..2026-09, single look: PASS iff win rate >= base + 5 points AND mean R >= base mean R - 0.01 AND paired
bootstrap P(mean R(M) - mean R(base) < -0.05) <= 0.10 (no real profit loss) AND ES (cost 0.75 / 0.95) mean R(M) >= ES base - 0.01.
Script futures/ny_box/management.py, output MANAGEMENT_OUTPUT.txt.
