# Related studies: the NY box rule and its follow-ups

These are the pre-registered tests run around the one rule that held up, the **NY box breakout on NQ**: box
09:00-09:30 New York, first 5-minute close outside the box by 10:30, 15-minute SMA50/200 trend filter, stop at the
other side of the box, 3R target, flat at 16:00. Each folder keeps the pre-registration (`PREREG_*.md`) with the
sha256 it was hashed to before the run (check with `sha256sum -c PREREG_X.md.sha256`), the script and its output,
copied verbatim except for two kinds of edit: data paths now read `BREAKOUT_DATA` (and `BREAKOUT_DOW` for the Dow CFD
bars, which are not included), and 14 pre-registrations were redacted of third-party names, private paths and informal request quotes
(`ny_box/REDACTIONS.md` lists their original pre-run hashes). Scripts write their outputs to the current directory; trade files live in `trades/`.

DEV = 2019-10 to 2022-12, TEST = 2023-01 to 2026-09, costs NQ 1.0 / ES 0.75 / GC 0.32 / SI 0.008 points per round trip.

| Study | Question | Result | Files |
|---|---|---|---|
| NY box rule | Does the box rule make money on NQ, and on ES / GC / SI? | **NQ SHOWN**: 884 trades, +0.161 R, P 0.002, 7 of 8 years positive, +0.138 R at 2x costs. ES -0.040, GC +0.080 (P 0.05), SI +0.019 | `ny_box/PREREG_NY_BOX_REEL.md`, `ny_box_reel.py`, `NY_BOX_REEL_OUTPUT.txt`, `NY_BOX_REEL_CHECKS_OUTPUT.txt` |
| Optimiser | Does any of 5,184 box / entry / cutoff / stop / target / filter configs beat the baseline? | No. The DEV-best configs fell back on TEST (+0.302 R at P 0.052, and -0.034 R); the baseline stays | `PREREG_NY_BOX_OPT.md`, `ny_box_opt.py`, `NY_BOX_OPT_OUTPUT.txt`, `NY_BOX_OPT_DEV_GRID.csv` |
| New markets | Same rule at the London open (NQ, ES, GC, SI) and on the Dow at the NY open | 0 of 5 shown; every one negative after costs | `PREREG_BOX_NEWMARKETS.md`, `box_newmarkets.py`, `BOX_NEWMARKETS_OUTPUT.txt` |
| Narrow box | Do narrow-box days (an NQ in-sample observation) win more on ES / GC / SI? | NOT SHOWN: narrow days were worse (-0.060 R vs +0.017 R), P 0.55 | `PREREG_NARROW_BOX.md`, `narrow_box.py`, `NARROW_BOX_OUTPUT.txt` |
| Limit entry | Does a limit order at the box edge beat a market entry? | NOT SHOWN: adverse selection, since the missed fills are the big winners (+1.81 R on missed days) | `PREREG_BOX_LIMIT.md`, `box_limit.py`, `BOX_LIMIT_OUTPUT.txt` |
| Management | Partials at 1R / 1.5R, or a trailing stop? | NOT SHOWN: higher win rate (51% vs 38%), lower R (+0.133 vs +0.217) | `PREREG_MANAGEMENT.md`, `management.py`, `MANAGEMENT_OUTPUT.txt` |
| Second edge | Three other NY-session setups to run alongside the box | 0 of 3 shown | `PREREG_SECOND_EDGE.md`, `second_edge.py`, `SECOND_EDGE_OUTPUT.txt` |
| Win days | Which days (10 features known at entry) win more? | The one DEV-picked skip rule: NOT SHOWN (+0.015 R, P 0.34) | `PREREG_WIN_DAYS.md`, `win_days.py`, `WIN_DAYS_OUTPUT.txt`, `WIN_DAYS_FEATURES.csv` |
| 70% at 1:2 | Is there a condition cell with >= 70% wins at a 2R target? | 0 of 432 cells reached 70% on DEV; smaller targets raise the win rate and lower R (`WINRATE_70_OUTPUT.txt`) | `PREREG_SEVENTY.md`, `seventy.py`, `SEVENTY_OUTPUT.txt` |
| Streaks | Do streak / equity-curve filters help? | **SHOWN: skip the signal after a winning one.** TEST +0.343 R vs +0.217 R, 41.6% vs 38.3% wins, perm P 0.016, better in both halves | `PREREG_STREAKS.md`, `streaks.py`, `STREAKS_OUTPUT.txt` |
| Tokyo | The same rule at the Tokyo open | 0 of 4 shown (NQ +0.018 R, the rest negative) | `PREREG_BOX_TOKYO.md`, `box_tokyo.py`, `BOX_TOKYO_OUTPUT.txt` |
| Session grid | 72 box / entry-bar / filter / stop / target variants per session, London and Tokyo, on NQ | 0 eligible on DEV in either session | `PREREG_SESSION_BREAKOUTS.md`, `session_breakouts.py`, `SESSION_BREAKOUTS_OUTPUT.txt` |
| 1R / 0.5R + direction | The rule at 1R and 0.5R targets with 9 direction filters (incl. a strong breaking candle), NQ / ES / GC / SI | 0 of 8 shown. 0.5R wins about 70% and nets about 0 R; best was gold 0.5R with the strong candle (P 0.08) | `PREREG_ONE_R_DIRECTION.md`, `one_r_direction.py`, `ONE_R_DIRECTION_OUTPUT.txt` |
| Perps | The rule on Binance BTC / ETH perps, three sessions | 0 of 6 shown: +0.11-0.12 R gross, but costs take 0.18-0.34 R | `perps/PREREG_PERPS_BOX.md`, `perps_box.py`, `PERPS_BOX_OUTPUT.txt` |

## Earlier first pass: session breakouts on CFD data

`session_breakout_cfd/` is the study this repo grew out of, merged in with its history (it was a separate repo).
Opening-range breakouts on Nasdaq 100, S&P 500, DAX and gold, broker CFD bid/ask 1-minute bars 2013-2026, costs from
the recorded spread, Asia / London / New York opens: **0 of 216 variants pass**. Self-contained: its own plan
(`docs/PLAN.md`), engine (`src/sbs/`), tests and report; its 7 tests also run with the root `pytest`.

Top-3 equity curves and R stats for each study: `results/top3/TOP3.md` (built by `scripts/top3_cards.py`).
