# Report: intraday breakouts on futures and crypto perps

## Verdict
**0 of 288 symbol / session / breakout cells passed.** No cell cleared the DEV stage (Benjamini-Hochberg at q = 0.10 over
288 one-sided tests on 2019-2022), so no cell was eligible for the TEST stage, exactly as fixed in `docs/PLAN.md`.
After costs, 90 of 288 cells were positive on TEST (2023-2026) and 9 had p < 0.05, about what 288 coin flips would give.

## What the numbers say
![heatmap](results/figures/heatmap_family.png)

- **Before costs most breakouts are slightly positive** (+0.02 to +0.05 R a trade on average per family), **after costs most
  are negative.** Costs decide the result more than the entry rule does.
- **Crypto perps lose the most** (BTC -0.21 R, ETH -0.15 R per trade on average): their opening ranges are tight relative to
  a 0.15% round-trip cost, so each trade pays 0.2-0.35 R in fees.
- **The New York open is the only session with a consistent tilt** (57 of 96 NY cells positive over all years; London 13 of 96,
  Tokyo 4 of 96). Tokyo is negative even before costs.
- **NQ at the New York open is the strongest corner of the grid.** Every family is positive there over 2019-2026, and the
  best TEST cell is NQ / NY / pre-open box / 3R / trend filter (+0.217 R, 499 trades, p 0.002, both TEST halves positive,
  +0.198 R at 2x costs). But its DEV result was weak (+0.087 R, p 0.14), so under the plan it never reached TEST, and it is
  also the rule the author had found earlier on the same data (disclosed in the plan), so it is not independent evidence.
- **DEV ranks did carry over to TEST** (Spearman +0.69 across cells), mostly because the losing cells (crypto, Tokyo) lose in
  both periods; the winners were not strong enough in 2019-2022 to survive a 288-test correction.

![dev vs test](results/figures/dev_vs_test.png)

## Tables
Family, symbol and session summaries and the DEV top 10: `results/report_tables.md`. Every cell: `results/verdicts.csv`.
Every trade: `results/trades/`.

![equity](results/figures/equity_curves.png)

## Phase 2: every London breakout on CME futures
Plan `docs/PLAN_LONDON.md` (hashed and committed before the run); code `src/breakout/london.py`, `scripts/run_london.py`;
results `results/london/` (`verdicts.csv` every cell, `summary.txt`, trades per market).

**0 of 3,320 cells passed.** Only 16 cells had DEV P <= 0.05, fewer than the ~166 chance alone gives, and none cleared
Benjamini-Hochberg, so none reached TEST.

- Before costs 51% of cells are positive: a coin flip. After costs about 20%.
- Target size changes the win rate, not the edge: 66% / 50% / 37% / 33% wins at 0.5 / 1 / 2 / 3 R, all about -0.05 R a trade.
- DEV winners did not hold: the best DEV cells (squeeze on ES and NQ, +0.3 R) were negative on TEST.
- The most consistent London cell is NQ, 60-minute opening range, stop order, trend filter, 3R (+0.22 R DEV, +0.12 R
  TEST, both halves positive, TEST P 0.08): the same idea as the NY box, a lead for forward testing only.
- NQ fades of the pre-London box and the Asian range held to the close look good in total R but win 13-18% of trades
  with 50-100 R drawdowns.

## Related studies
The NY box rule and 13 pre-registered follow-ups, with hashes, code and outputs: `studies/README.md`.

## Top 3 per study
Equity curves and R stats of the three best variants of every study (hindsight ranking, descriptive):
`results/top3/TOP3.md`.

## Limits
- One cost level per market (CME: 1 tick-ish round trip incl. slippage; perps: taker 0.05% a side + slippage + funding
  allowance). Maker-only execution would cut crypto costs but also misses fast breakouts.
- Continuous front-month CME data, no roll adjustment inside a session; 1-minute bars, so the order of stop and target within
  one bar is unknown (the stop is assumed first, which is conservative).
- 2019-2026 is one regime-rich but short window; 288 cells at q = 0.10 is a strict bar for effects of +0.1 R.

## Changes after results were seen
None to rules, parameters or costs. `matplotlib`/`tabulate` were installed to draw the report.

*Hypothetical backtested results; not investment advice.*
