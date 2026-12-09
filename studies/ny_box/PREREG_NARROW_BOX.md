# PREREG: narrow-box filter, replication on markets it was never looked at (Kami 8 Dec 2026: "make the win rate higher filtering")
Registered 2026-12-08 before any run. Lead from WIN_DAYS_OUTPUT.txt (NQ, post-hoc): box width / ATR14 in the lowest DEV
tercile made +0.44R (2019-22) and +0.39R (2023-26) vs about +0.16 overall.
Filter (frozen): trade the base rule (PREREG_NY_BOX_REEL.md) only when box width (09:00-09:30 high-low) / ATR14 < 0.1122
(ATR14 = mean of the prior 14 days' 09:30-16:00 high-low; cut = NQ DEV 1/3 quantile, no re-fitting per market).
Test markets (never used for this filter): ES (cost 0.75), GC (0.32), SI (0.008), Databento 2019-10..2026-09.
Bar, pooled over ES+GC+SI: PASS iff mean R(kept) - mean R(all) >= +0.10 AND win rate(kept) - win rate(all) >= +3 points
AND permutation P (random skips of the same count, per market, pooled) <= 0.05 AND mean R(kept) > 0.
Per-market numbers descriptive. NQ shown for reference only (in-sample). Script futures/ny_box/narrow_box.py.
