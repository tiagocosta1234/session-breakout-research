# Report: session opening-range breakouts, 2021–2026

**Short answer: no.** None of the 216 pre-registered breakout variants passed the training criterion
(t ≥ 3.3 after costs), so, as the plan requires, the locked 2025–2026 test was not used to pick or
confirm anything. Index breakouts at the New York and Frankfurt opens are mildly positive in most years;
gold breakouts lose money in every session. Nothing here is strong enough to trade.

## 1. Setup (summary of [docs/PLAN.md](docs/PLAN.md))

- Markets and sessions: Nasdaq 100 and S&P 500 at the New York open, DAX at the Frankfurt open,
  gold at the Tokyo, London and New York opens (6 pairs).
- Data: broker CFD history, 1-minute bid and ask candles, October 2021 to October 2026
  (plan revision 1.1; the originally planned 2013–2026 Dukascopy history could not be downloaded
  in practice).
- Rule: opening range of N ∈ {5, 15, 30, 60} minutes; enter on the first 1-minute close outside it
  (within 3 hours); stop on the other side (capped at 1.5 × the 20-day average range); exit at 1R, 2R
  or the session close; filter none / prior-day direction / narrow range. 36 variants per pair.
- Costs: the recorded spread at the entry bar plus 25% of it as slippage, on every trade.
- Splits: train Oct 2021–Dec 2023, validation 2024, locked test Jan 2025–Oct 2026.

## 2. Results on train and validation

| Criterion (all must hold) | Variants passing (of 216) |
|---|---|
| 1. Train mean > 0 and t ≥ 3.3 | **0** |
| 2. Validation mean > 0 and t ≥ 2.0 | 2 |
| 4. Positive at 2× costs (train + validation) | 85 |
| 5. ≥ 3 of 4 neighbouring variants positive on train | 85 |
| 6. No year > 40% of profit | 8 |
| **All of 1, 2, 4, 5, 6** | **0** |

117 of 216 variants are positive on train and 87 on validation; 71 are positive on both. That is close
to what chance would give for a family centred near zero.

By market (averages over the 36 variants of each pair):

| Market, session | Avg train R/trade | Best train t | Avg validation R/trade | Variants positive on train |
|---|---|---|---|---|
| DAX, Frankfurt | +0.099 | 2.65 | +0.020 | 31 / 36 |
| Nasdaq 100, New York | +0.052 | 3.03 | +0.116 | 31 / 36 |
| S&P 500, New York | +0.041 | 1.79 | −0.005 | 30 / 36 |
| Gold, New York | −0.010 | 1.36 | −0.093 | 19 / 36 |
| Gold, London | −0.047 | 0.88 | −0.153 | 6 / 36 |
| Gold, Tokyo | −0.135 | −0.72 | −0.145 | 0 / 36 |

The best single variant on train (Nasdaq, 5-minute range, narrow-range filter, hold to the close:
+0.41R, t = 3.03) misses the bar and falls to +0.08R on validation.

Reference variant (15-minute range, hold to the close, no filter), mean R per trade by year:

| | 2021* | 2022 | 2023 | 2024 | 2025 | 2026* |
|---|---|---|---|---|---|---|
| DAX | +0.06 | +0.21 | −0.02 | +0.06 | +0.12 | −0.11 |
| S&P 500 | −0.04 | +0.14 | +0.05 | +0.02 | +0.08 | −0.04 |
| Nasdaq 100 | +0.31 | +0.08 | +0.03 | +0.10 | +0.06 | −0.14 |
| Gold, New York | −0.13 | +0.11 | 0.00 | −0.10 | +0.07 | −0.07 |
| Gold, London | −0.21 | −0.02 | −0.13 | −0.24 | −0.05 | +0.07 |
| Gold, Tokyo | −0.40 | −0.16 | −0.07 | −0.14 | −0.12 | +0.25 |

\* partial years. 2025 and 2026 are the locked period, shown here for context only (see section 4).

![15-minute ORB, train and validation](results/figures/reference_15min.png)

## 3. Reading the results

- **Index opens lean positive, but weakly.** Most index variants make a little after costs, yet no
  version clears a multiple-testing-adjusted bar, and the best ones shrink on validation. That pattern
  (best in-sample, weaker out of sample) is what selection noise looks like.
- **Gold breakouts lose.** Every Tokyo variant and almost every London one is negative after the
  spread. A breakout at those opens is more often a false start than a trend.
- **Costs matter but are not the whole story.** 85 variants survive double costs; the problem is not
  the spread, it is that the gross edge is too small to separate from luck in five years.

## 4. Exploratory look at the locked period (not part of pass/fail)

Because nothing passed, the plan did not open the test set. For context only, the five best train
variants were checked on Jan 2025–Oct 2026 after the decision above was fixed:

| Variant | Train | Validation | Test (n) | Test t |
|---|---|---|---|---|
| Nasdaq 5-min, narrow, close | +0.41 | +0.08 | +0.05 (225) | 0.39 |
| DAX 60-min, prior-day, close | +0.23 | +0.05 | +0.07 (194) | 0.78 |
| DAX 60-min, narrow, 1R | +0.14 | +0.05 | +0.00 (208) | 0.03 |
| DAX 15-min, prior-day, close | +0.31 | +0.15 | −0.02 (213) | −0.20 |
| DAX 60-min, narrow, close | +0.21 | +0.18 | +0.16 (208) | 1.47 |

All near zero, none significant. This agrees with the main result.

## 5. Limitations

- Five years of CFD data, not 13 years of futures; a weak but real effect could be missed.
- One broker's prices and spreads; another feed would give slightly different fills.
- Stops and targets are filled at their price; with a stop first when a bar touches both. Real
  slippage on fast opens can be larger than the 25% allowance.
- Only one rule family. Other definitions of a breakout (volume, volatility regimes, multi-day ranges)
  were not tested and are not covered by this conclusion.

## 6. Deviations from the plan

- Revision 1.1 (data source, splits, cost model, test-trade minimum), written before any backtest.
- Walk-forward analysis was planned "on the finalists"; there were none, so it was not run.
- Section 4 looks at the locked period after the pass/fail decision, labelled as exploratory.

## Reproduce

```
python scripts/import_cfd.py <export>.parquet NQ    # likewise ES, DAX, GC
python scripts/run_study.py
pytest
```
