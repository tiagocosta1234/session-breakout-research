# PREREG: a second NQ stream alongside the NY box (Kami 8 Dec 2026: "go #2")
Registered 2026-12-08 before any run. Each rule below has never been run in this repo as a stand-alone stream.
Base stream (unchanged): NY box, PREREG_NY_BOX_REEL.md. Engine pieces, costs (NQ 1.0 pt) and bar order as in box_limit.py
(same-bar stop+target -> stop; target only from the bar after entry; flat 16:00 NY). Entries are at market on the 5m close.

## H1 trapped break (days the base rule skips)
Day where the first 5m close outside the 09:00-09:30 box (by 10:30) is AGAINST the 15m SMA50/200 trend (base = no trade).
Later, up to the 5m candle closing 11:00, the first 5m close outside the OTHER side of the box, in the trend direction -> enter.
Stop = the far side of the box (risk = close - opposite edge), target 3R.
## H2 afternoon box
Box = 13:00-13:30 NY. First 5m close outside it by 14:30, side must agree with the 15m SMA50/200 trend, else no trade.
Stop = other side of the box, target 3R, flat 16:00. Every weekday, independent of the morning.
## H3 stop-and-reverse
Days the base trade is stopped out before 11:30: on the first 5m close (by 12:00) outside the box on the side OPPOSITE the
base trade, enter that way (no trend filter). Stop = the other side of the box, target 3R.

## Bar (per hypothesis, Bonferroni over 3)
NQ 2019-10..2026-09: PASS iff mean R >= +0.10 AND bootstrap P(mean <= 0) <= 0.0167 AND >= 5 of 8 years with mean R > 0
AND ES replication (cost 0.75) mean R > 0. Anything else NOT SHOWN, never used in a plan, never re-tuned.
## Secondary
Trades/yr, daily-R correlation with the base stream, combined base+passing R/yr and maxDD. DEV 2019-22 / TEST 2023-26 split shown.
Script second_edge.py, output SECOND_EDGE_OUTPUT.txt.
