# PREREG: NY 9:00-9:30 box breakout (StrategyLab reel, Instagram DgqTVpQR2xv, 7 Dec 2026)
Registered 2026-12-08 before any run. Rules read from the video frames (Kami: "test the strategy from the video").

## Rules (as shown in the reel)
- Market: NQ futures (Databento NQ.F continuous 1m, 2019-10 .. 2026-09-25), times New York.
- Box = high / low of 09:00-09:30 ET (1m bars 09:00..09:29).
- From 09:30, 5-minute candles (09:30-09:35, ...). First 5m candle that CLOSES outside the box -> enter at that close, in the break direction. Last candle eligible closes 10:30; no close outside by 10:30 -> no trade. One trade a day.
- Stop = other side of the box. Target = 3R. Neither hit -> flat at 16:00 ET close.
- Trend filter (primary): 15m chart, SMA50 vs SMA200 on the last COMPLETED 15m bar before entry (24h bars); longs only if SMA50 > SMA200, shorts only if below.
- Same-bar stop and target -> stop (conservative). R = (points - cost) / box-side risk.
- Cost: 1.0 pt per trade on NQ (the video's own figure; MNQ fees $1.22 RT = 0.61 pt + ~2 ticks slip ~ same).

## Video's claims to check
Unfiltered 2,737 trades +0.08 R; filtered 1,371 trades, 37.3% wins, +0.17 R, PF 1.26, max DD 26 R; 2016-22 +0.15 R, 2023-today +0.21 R.

## Primary test and bar (single look)
NQ, filtered, 1 pt cost, 2019-10..2026-09: SHOWN iff mean R >= +0.10 AND bootstrap P(mean <= 0) <= 0.05 AND >= 5 of 8 calendar years (2019 partial .. 2026 partial) with mean R > 0.

## Secondary (descriptive, no re-tuning)
- NQ unfiltered; NQ filtered at 2 pt cost; 2.5 / 3.5 / 4 R targets.
- Replication on markets the video never showed, same rules, untouched: ES (cost 0.75 pt), GC (cost 0.32 pt), SI (cost 0.008).
- Sizing view at MNQ: R per trade -> what it means for a 1:3 bracket in a $1,000-trailing account.
No parameter is changed after seeing results. Script: ny_box_reel.py, output NY_BOX_REEL_OUTPUT.txt.
