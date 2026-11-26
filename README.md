# Session breakout study

Do opening-range breakouts at the Asia, London and New York opens still make money after costs?

This repo tests one family of rules (opening-range breakouts) on the Nasdaq 100, S&P 500, DAX and gold,
with 1-minute data from 2013 to 2026. The plan and the pass criteria were written down before any
backtest was run: see [docs/PLAN.md](docs/PLAN.md).

Status: work in progress.

## Layout

```
docs/PLAN.md        question, data, rules, splits, pass criteria
src/sbs/data.py     Dukascopy 1-minute downloader and loader
src/sbs/sessions.py session clocks in each exchange's own time zone
scripts/            command-line entry points
tests/              unit tests (pytest)
```

## Reproduce

```
pip install -r requirements.txt
python scripts/download.py all 2013-01-01 2026-11-25
pytest
```
