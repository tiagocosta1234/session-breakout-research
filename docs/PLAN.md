# Plan

Written before any backtest was run. The pass criteria below do not change after results are seen;
anything that does change is listed in the report under "Deviations".

## Question

Do opening-range breakouts at the start of the three main trading sessions (Asia, London, New York)
make money after realistic costs on liquid index and gold markets, and does any version hold up on
data it was not tuned on?

## Markets and data

| Code | Market | Source instrument | Main session(s) tested |
|---|---|---|---|
| NQ | Nasdaq 100 | Dukascopy `USATECHIDXUSD` | New York |
| ES | S&P 500 | Dukascopy `USA500IDXUSD` | New York |
| DAX | DAX 40 | Dukascopy `DEUIDXEUR` | London / Frankfurt |
| GC | Gold | Dukascopy `XAUUSD` | Asia, London, New York |

~~1-minute bid candles, January 2013 to November 2026.~~ See revision 1.1 below.

## Sessions (local exchange time, so daylight saving is handled by the exchange clock)

| Session | Open | Clock |
|---|---|---|
| Asia | 09:00 | Asia/Tokyo |
| London | 08:00 | Europe/London |
| Frankfurt (DAX) | 09:00 | Europe/Berlin |
| New York | 09:30 | America/New_York |

## Strategy family

Opening range (OR) = high and low of the first `N` minutes after the session open.

- `N` ∈ {5, 15, 30, 60}
- Entry: first 1-minute close outside the range, within the next 3 hours. One trade per session per day.
- Stop: the other side of the range (capped at 1.5 × the 20-day average OR width).
- Exit, one of: fixed target at 1R, 2R; or hold to the session close (New York 16:00, London 16:30, Tokyo 15:00).
- Direction filter, one of: none; only with the prior day's direction; only when the OR width is below
  its 20-day median ("narrow range").

That is 4 × 3 × 3 = 36 variants per market-session pair, 6 pairs → 216 variants in total. This number
is fixed now and used to correct for multiple testing.

Fills: entry at the close of the signal bar, stop and target filled at their price; if a bar touches
both, the stop is assumed first. No look-ahead: every value used at a bar is known at that bar's close.

## Costs

Round-trip cost per trade, in index points / dollars: NQ 1.0, ES 0.5, DAX 2.0, GC 0.40.
Cost stress test: everything is re-run at 2× and 3× cost.

## Splits

| Period | Dates | Use |
|---|---|---|
| Train | 2013-01 → 2019-12 | Choose candidates |
| Validation | 2020-01 → 2022-12 | Confirm candidates |
| Locked test | 2023-01 → 2026-11 | Opened once, at the end |

Walk-forward check on the finalists: 3-year fit window, 1-year step.

## Pass criteria (all must hold)

1. Train: average result > 0 after costs, t-statistic ≥ 3.3 (≈ Bonferroni 5% for 216 variants).
2. Validation: average > 0 after costs, t ≥ 2.0.
3. Locked test: average > 0 after costs, at least 200 trades.
4. Still positive at 2× cost on train + validation.
5. Neighbours: at least 3 of the 4 nearest variants (one setting changed) positive on train.
6. No single year contributes more than 40% of total profit.

A variant that fails any criterion is reported as failed. If nothing passes, that is the result.

## Revision 1.1 (same evening, before any backtest was run)

The Dukascopy feed throttled bulk downloads to about 20 seconds per day of data, which makes the
2013–2026 history impractical. The study switches to broker CFD history that was already
available: 1-minute **bid and ask** candles for US100 (Nasdaq 100), US500 (S&P 500), GER40 (DAX) and
XAUUSD (gold), **October 2021 to October 2026**. Server time is New York + 7 hours (checked: the 08:30 ET
US data-release spike sits at 15:30 server time in both winter and summer). Signals use bid candles;
costs use the recorded spread.

Changes that follow from this, all decided before any result:

| Item | Was | Now |
|---|---|---|
| Train | 2013–2019 | 2021-10 → 2023-12 |
| Validation | 2020–2022 | 2024-01 → 2024-12 |
| Locked test | 2023 → 2026-11 | 2025-01 → 2026-10 |
| Costs | fixed points | median recorded spread of the market at that session open + 0.25 × spread slippage, per trade |
| Walk-forward | 3y fit / 1y step | 1y fit / 6-month step |
| Test trades needed | 200 | 150 |

Everything else (rules, 216 variants, pass criteria 1, 2, 4, 5, 6) is unchanged.

## Outputs

- `results/` tables per split, equity curves, cost stress, walk-forward.
- `REPORT.md` with method, results, failures, deviations and limitations.
