# PREREG: frozen box rule on new markets and sessions (Kami 8 Dec 2026: "push and start #1")
Registered 2026-12-08 before any run. Goal: more trades a year from the SAME frozen rule (PREREG_NY_BOX_REEL.md), no re-tuning.
Nothing here has been run on these market/session pairs before.

## Frozen rule (unchanged)
Box = high/low of the 30 min before the session open (1m bars). From the open, 5m candles; the first 5m candle that CLOSES
outside the box = entry at that close in the break direction; last eligible candle closes 60 min after the open.
15m SMA50 vs SMA200 (last completed 15m bar, 24h bars) must agree with the side, else no trade that day.
Stop = other side of the box, target 3R, same-bar stop+target -> stop, else flat at the session close. One trade a day per market.

## Tests (5 hypotheses)
- H1 NY Dow: broker US30 CFD 1m (DOW_M1_rates.parquet, 2022-01..2026-10), mid of bid/ask, times = server - 7 h = New York.
  Box 09:00-09:30 NY, signals close by 10:30, flat 16:00 NY. Cost 4.4 pt (MYM-equivalent, as in PREREG_DOW_US30.md).
- H2-H5 London on NQ, ES, GC, SI (Databento 1m, 2019-10..2026-09), times Europe/London:
  box 07:30-08:00, signals close by 09:00, flat 16:30 London. Costs as the reel test: NQ 1.0, ES 0.75, GC 0.32, SI 0.008.
- Descriptive only: London on Dow (cost 4.4).

## Bar (per hypothesis, Bonferroni for 5 looks)
PASS iff mean R >= +0.10 AND bootstrap P(mean <= 0) <= 0.01 AND years with mean R > 0 >= 5 of 8 (H2-H5) / 4 of 5 (H1).
Anything else = NOT SHOWN, and it is not used in any plan. No parameter changes after seeing results.

## Secondary (descriptive)
Daily-R correlation of each stream with the NQ NY stream; trades a year. If anything passes, rerun the
cash-flow plan with NQ NY + the passing stream(s).
Script: box_newmarkets.py, output BOX_NEWMARKETS_OUTPUT.txt.
