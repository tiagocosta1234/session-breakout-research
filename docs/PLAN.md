# Plan and pass criteria (written and committed before any result was computed)

## Question
Do simple intraday breakout strategies make money after costs on liquid futures and crypto perps, at the three main
session opens (Tokyo, London, New York)? Which symbol / session / breakout combinations, if any, survive an untouched test period?

## Universe
| Symbol | Market | Data | Cost per trade (round trip, incl. slippage) |
|---|---|---|---|
| NQ | Nasdaq-100 E-mini | CME 1-minute, 2019-10 .. 2026-09 | 1.0 point |
| ES | S&P 500 E-mini | CME 1-minute, 2019-10 .. 2026-09 | 0.75 point |
| GC | Gold | CME 1-minute, 2019-10 .. 2026-09 | 0.32 |
| SI | Silver | CME 1-minute, 2019-10 .. 2026-09 | 0.008 |
| BTC | BTCUSDT perpetual | Binance 1-minute, 2020-01 .. 2026-11 | 0.15% of price |
| ETH | ETHUSDT perpetual | Binance 1-minute, 2020-01 .. 2026-11 | 0.15% of price |

## Sessions (local exchange-area time, daylight saving handled by the time zone)
| Session | Open | Flat by |
|---|---|---|
| TKY | 09:00 Asia/Tokyo | 15:00 |
| LDN | 08:00 Europe/London | 16:30 |
| NY | 09:30 America/New_York | 16:00 |
Weekdays only; a session-day needs at least 75% of its 1-minute bars.

## Breakout families (16 variants per symbol-session, 288 cells in total)
Common rules: at most one trade per session-day; entry at the close of the signal bar; stop and target fixed at entry;
if stop and target are both touched in the same 1-minute bar the stop counts; otherwise flat at the session's flat time.
R = (P&L - cost) / initial risk.
- **B1 pre-open box** (4): box = high/low of the 30 minutes before the open; first 5-minute close outside the box by open + 60;
  stop at the other side of the box; target 2R / 3R; trend filter on / off (15-minute SMA50 vs SMA200 must agree with the side).
- **B2 opening-range breakout** (4): range = first 15 / 30 minutes after the open; first 5-minute close outside it within the
  next 90 minutes; stop at the other side of the range; target 2R / 3R.
- **B3 prior-session range** (2): range = high/low of the previous session-day's open .. flat window; first 5-minute close outside
  it within 120 minutes of the open; stop 0.5 x ATR14 (of session-day ranges); target 2R / 3R.
- **B4 volatility breakout** (4): level = session open +/- k x ATR14, k = 0.25 / 0.5; first 1-minute close beyond a level
  within 120 minutes; stop at the session open price; target 2R / 3R.
- **B5 intraday Donchian** (2): first 5-minute close above the highest high (below the lowest low) of the previous 12 five-minute
  bars, within 120 minutes of the open; stop at the other side of that 12-bar channel; target 2R / 3R.

## Splits
DEV = start .. 2022-12-31. TEST = 2023-01-01 .. end (locked until the DEV stage is frozen in `results/dev_stage.csv`).

## Pass criteria
Stage 1 (DEV, all 288 cells): one-sided t-test p-value of mean R > 0; Benjamini-Hochberg at q = 0.10 across all 288 cells;
survivors also need DEV mean R >= +0.05 and >= 100 DEV trades.
Stage 2 (TEST, Stage-1 survivors only), a cell PASSES only if all hold:
1. TEST mean R >= +0.10;
2. TEST one-sided p <= 0.05 / (number of Stage-1 survivors) (Bonferroni);
3. mean R > 0 in both TEST halves (2023-24 and 2025-26);
4. mean R > 0 at 2x costs on TEST.
Everything else is NOT SHOWN. No rule, parameter or cost changes after results are seen; any bug fix after that is listed in
`REPORT.md` with its effect.

## Disclosure
The NQ / NY / B1 / 3R / trend-on cell is the rule this author found earlier on the same NQ data (2019-26), so that cell's
result is not independent evidence; it is reported but flagged.
