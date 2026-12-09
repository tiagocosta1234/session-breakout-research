# Do intraday breakout strategies work on futures?

> A pre-registered test of 5 breakout families on 6 markets (NQ, ES, gold, silver, BTC and ETH perps) at the Tokyo, London
> and New York opens: 288 cells, 2019-2026, 1-minute data, realistic costs. Plan and pass criteria: `docs/PLAN.md`
> (committed before any result).

## Result in one paragraph
**None of the 288 cells passed.** No cell cleared a Benjamini-Hochberg screen on 2019-2022, so none reached the locked
2023-2026 test. Breakouts are slightly positive before costs and mostly negative after them; crypto perps and the Tokyo open
are the worst. The one consistent pocket is **NQ at the New York open**: every family is positive there, and the pre-open
box with a trend filter made +0.22 R a trade on 2023-2026 (p 0.002), but it was too weak in 2019-2022 to survive the
multiple-testing bar, so it stays a candidate for forward testing, not a proven edge. Full report: **[REPORT.md](REPORT.md)**.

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
pytest
```

## Layout
`src/breakout/` code · `scripts/` pipeline · `results/` tables, trades and figures · `docs/` plan, strategies, data · `tests/`.

*Built with AI-assisted development; research design, review and decisions by me.*

*Hypothetical backtested results; not investment advice.*
