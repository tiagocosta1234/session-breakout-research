# Session breakout study

> Earlier first pass of the [futures study](../../README.md), on CFD data; merged in from its own repo with
> its history. The futures follow-up (CME data, more rule types, 3,608 cells) is in the main README.

Do opening-range breakouts at the Asia, London and New York opens still make money after costs?

This study tests one family of rules (opening-range breakouts) on the Nasdaq 100, S&P 500, DAX and gold,
with 1-minute data from 2013 to 2026. The plan and the pass criteria were written down before any
backtest was run: see [docs/PLAN.md](docs/PLAN.md).

**Result:** none of the 216 variants passed. Index breakouts at the New York and Frankfurt opens lean
slightly positive but do not clear a multiple-testing bar; gold breakouts lose in every session.
Full write-up: [REPORT.md](REPORT.md).

## Layout

```
docs/PLAN.md        question, data, rules, splits, pass criteria
src/sbs/data.py     data loader (+ Dukascopy downloader)
src/sbs/strategy.py opening-range breakout engine, results in R
scripts/run_study.py runs the whole study; results/ holds the tables and figure
src/sbs/sessions.py session clocks in each exchange's own time zone
scripts/            command-line entry points
tests/              unit tests (pytest)
```

## Reproduce

```
pip install -r requirements.txt
python scripts/import_cfd.py <export>.parquet NQ   # 1-minute bid/ask export per market
python scripts/run_study.py
pytest
```
