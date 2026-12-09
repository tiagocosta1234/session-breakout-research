# Do intraday breakout strategies work on futures?

[![tests](https://github.com/tiagocosta1234/session-breakout-research/actions/workflows/tests.yml/badge.svg)](https://github.com/tiagocosta1234/session-breakout-research/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> A pre-registered test of 5 breakout families on 6 markets (NQ, ES, gold, silver, BTC and ETH perps) at the Tokyo, London
> and New York opens: 288 cells, 2019-2026, 1-minute data, realistic costs. Plan and pass criteria: `docs/PLAN.md`
> (committed before any result).

## Result in one paragraph
**None of the 288 cells passed.** No cell cleared a Benjamini-Hochberg screen on 2019-2022, so none reached the locked
2023-2026 test. Breakouts are slightly positive before costs and mostly negative after them; crypto perps and the Tokyo open
are the worst. The one consistent pocket is **NQ at the New York open**: every family is positive there, and the pre-open
box with a trend filter made +0.22 R a trade on 2023-2026 (p 0.002), but it was too weak in 2019-2022 to survive the
multiple-testing bar, so it stays a candidate for forward testing, not a proven edge. Full report: **[REPORT.md](REPORT.md)**.

**Phase 2: every London breakout on CME futures** (`docs/PLAN_LONDON.md`, hashed before the run): 10 breakout types
(opening ranges of 5-60 min, pre-London box, Asian range, prior-day range, Donchian, volatility, failed-breakout fade,
retest, inside bar, squeeze), 2 trigger types, 2 stops, 5 targets and 3 filters on NQ, ES, gold and silver:
**3,320 cells, 0 pass.** Before costs half the cells are positive, half negative; after costs about 1 in 5. No London
breakout on these markets survives a DEV screen.

**Related studies** (`studies/`): the NY box rule itself (SHOWN on NQ), and 13 pre-registered follow-ups on it:
optimiser, new markets, narrow box, limit entry, management, second edge, win-day features, 70% cells, streaks
(skip-after-a-win SHOWN), Tokyo, session grid, 1R / 0.5R with direction filters, crypto perps. Index: **[studies/README.md](studies/README.md)**.

**Earlier first pass on CFD data** (`studies/session_breakout_cfd/`, formerly its own repo): one opening-range breakout
family on Nasdaq 100, S&P 500, DAX and gold CFD bid/ask bars, 2013-2026, Asia / London / New York opens:
**216 variants, 0 pass.** Index breakouts at the NY and Frankfurt opens leaned slightly positive; gold lost in every
session. Same answer as the futures study, on a different data source and a longer history.

**Top 3 of every study** (equity curves + R stats, hindsight ranking): **[results/top3/TOP3.md](results/top3/TOP3.md)**.

![heatmap](results/figures/heatmap_family.png)

## How it was done
- 6 markets, 3 sessions (local time, daylight saving handled), 5 breakout families x 2-4 variants (`docs/STRATEGIES.md`).
- One trade per session-day, entry at the signal close, fixed stop and target, stop first when both hit in one bar,
  flat at the session close; costs per market, plus a 2x cost stress.
- DEV 2019-2022 with a false-discovery screen, then a single look at 2023-2026 with Bonferroni, both halves positive and 2x costs.
- Tests include a no-look-ahead check.

## Reproduce
```bash
pip install -r requirements.txt
python scripts/fetch_binance.py          # crypto data; CME data: see docs/DATA.md
python scripts/run_all.py && python scripts/make_report.py
python scripts/run_london.py            # phase 2
python scripts/top3_cards.py            # top-3 cards (EMA_STUDY=path to ema-futures-study, optional)
pytest
```

## Layout
`src/breakout/` code (`london.py` = phase 2) · `scripts/` pipeline · `results/` tables, trades, figures, `london/`, `top3/` · `studies/` the NY box rule and its follow-ups · `docs/` plans, strategies, data · `tests/`.

*Built with AI-assisted development; research design, review and decisions by me.*

*Hypothetical backtested results; not investment advice.*
