# Questions this study should be able to answer

Short answers; the details are in PLAN.md and REPORT.md.

1. **Why write the pass criteria before running anything?**
   If the bar is set after seeing results, it is easy (even unintentionally) to set it just below the
   best result. Fixing it first makes "no" a possible answer.

2. **Why t ≥ 3.3 on train and not the usual 2.0?**
   216 variants were tried. At t ≥ 2 roughly 5% of pure-noise variants (about 11) would pass by luck.
   3.3 is close to a Bonferroni-corrected 5% level for 216 tests.

3. **What is R?**
   The result of a trade divided by the money risked on it (entry to stop). +1R = won what was risked.
   It makes markets with different prices and volatility comparable.

4. **Why was the data source changed, and why is that acceptable?**
   The planned feed throttled downloads (~20 s per day of data). The switch was written down as
   revision 1.1 before any backtest, together with every change it caused. Changing a plan is fine;
   changing it after seeing results is not.

5. **How are costs modelled?**
   The recorded bid/ask spread at the entry bar, plus 25% of it as slippage, charged on every trade;
   then everything is re-run at 2× to see if results depend on the cost assumption.

6. **How is look-ahead prevented?**
   The range uses only its own N bars; entry happens at the close of the bar that breaks out; the exit
   path starts on the next bar. A unit test checks that the entry bar's own wick cannot stop the trade.

7. **Why was the locked test not opened?**
   The plan opens it only for variants that pass train and validation. None did. Opening it anyway to
   "see what works" would turn the test set into a second training set.

8. **But section 4 looks at the test period. Isn't that the same thing?**
   It happens after the decision is fixed, is labelled exploratory, and changes nothing. It is there to
   show the reader the result is not hiding a winner.

9. **Index breakouts were positive in most years. Why not call that an edge?**
   Positive on average is not the same as distinguishable from zero. With ~250 trades a year and a
   spread of outcomes of about ±1R per trade, +0.05R is well inside what luck produces, and the best
   variants weakened out of sample, which is the signature of selection noise.

10. **Why does gold lose at every open?**
    Its opens (especially Tokyo and London) produce many false breakouts relative to the spread paid.
    The study shows that it loses, not why; the "why" would be a separate hypothesis to test.

11. **What would you do next?**
    Longer futures history (to see if the weak index effect is real), a different breakout definition
    fixed in advance, or drop the family and test a different idea. Not: tweak these 216 variants until
    one passes.
