# Strategy specification

All five families trade at most once per session-day, enter at the close of the signal bar, keep the stop and target fixed,
count the stop when both are touched in the same 1-minute bar, and are flat at the session's flat time.
Results are in R: (P&L - cost) / initial risk. Times are local to the session's time zone.

| Family | Range / level | Signal | Stop | Variants |
|---|---|---|---|---|
| B1 pre-open box | high/low of the 30 min before the open | first 5-min close outside, by open + 60 | other side of the box | target 2R / 3R x trend filter on / off |
| B2 opening range | high/low of the first 15 / 30 min | first 5-min close outside, within the next 90 min | other side of the range | target 2R / 3R x range 15 / 30 |
| B3 prior-session range | previous session-day's high/low | first 5-min close outside, within 120 min of the open | 0.5 x ATR14 of session ranges | target 2R / 3R |
| B4 volatility breakout | open +/- k x ATR14, k = 0.25 / 0.5 | first 1-min close beyond, within 120 min | the session open | target 2R / 3R x k |
| B5 intraday Donchian | 12 previous 5-min bars (pre-open included) | first 5-min close beyond, within 120 min | other side of the channel | target 2R / 3R |

Trend filter (B1 only): 15-minute SMA50 vs SMA200 on 24-hour bars, last bar completed before the signal, must agree with the side.
