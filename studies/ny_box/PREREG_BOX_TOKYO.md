# PREREG: frozen box rule on the Tokyo session (Kami 8 Dec 2026: "test tokyo")
Registered 2026-12-08 before any run. Nothing here has been run on Tokyo before. Same frozen rule as PREREG_BOX_NEWMARKETS.md
(and PREREG_NY_BOX_REEL.md), no re-tuning; code reuses box_newmarkets.trades / summ unchanged.

## Frozen rule (unchanged)
Box = high/low of the 30 min before the session open (1m bars, >= 25 bars). From the open, 5m candles; the first 5m candle
that CLOSES outside the box = entry at that close in the break direction; last eligible candle closes 60 min after the open.
15m SMA50 vs SMA200 (last completed 15m bar, 24h bars) must agree with the side, else no trade that day.
Stop = other side of the box, target 3R, same-bar stop+target -> stop, else flat at the session close. One trade a day per market.

## Tests (4 hypotheses), times Asia/Tokyo, Databento CME 1m 2019-10..2026-09
Box 08:30-09:00 JST, signals close by 10:00 JST, flat 15:00 JST (session needs >= 75% of its 1m bars).
- T1 NQ (cost 1.0 pt), T2 ES (0.75), T3 GC (0.32), T4 SI (0.008).

## Bar (per hypothesis, Bonferroni for 4 looks)
PASS iff mean R >= +0.10 AND bootstrap P(mean <= 0) <= 0.01 AND years with mean R > 0 >= 5 of 8.
Anything else = NOT SHOWN, and it is not used in any plan or in the live bot. No parameter changes after seeing results.
Secondary (descriptive): daily-R correlation with the NQ NY stream; trades a year.
Script: futures/ny_box/box_tokyo.py, output BOX_TOKYO_OUTPUT.txt.
