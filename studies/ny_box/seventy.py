"""70%+ win cells at 1:2 on the NQ box. Rules: PREREG_SEVENTY.md (hashed before this ran)."""
import io, contextlib, itertools, numpy as np, pandas as pd
from scipy.stats import binom
with contextlib.redirect_stdout(io.StringIO()):
    from ny_box_reel import load, sma_trend
    from box_limit import signals
    from management import sim
d = load("NQ")
rows = []
for day, side, tend, c, hi, lo, s in signals(d, sma_trend(d)):
    stop = lo if side == 1 else hi; risk = abs(c - stop)
    if risk > 0: rows.append((day, (sim(s[s.index >= tend], side, c, risk, "BASE", k=2.0) - 1.0) / risk - 0.05))
R2 = pd.DataFrame(rows, columns=["day", "r2"])
F = pd.read_csv("WIN_DAYS_FEATURES.csv", parse_dates=["day"]).merge(R2, on="day")
dev, test = F[F.day < "2023-01-01"].copy(), F[F.day >= "2023-01-01"].copy()
feats = [f"F{i}" for i in range(1, 11)]
for f in feats:
    if f in ("F7", "F8"):
        dev[f + "b"], test[f + "b"] = dev[f].astype(int), test[f].astype(int)
    else:
        cuts = np.quantile(dev[f], [1 / 3, 2 / 3])
        dev[f + "b"], test[f + "b"] = np.digitize(dev[f], cuts), np.digitize(test[f], cuts)
conds = [(f, v) for f in feats for v in sorted(dev[f + "b"].unique())]
cells = [(c,) for c in conds] + [(a, b) for a, b in itertools.combinations(conds, 2) if a[0] != b[0]]
mask = lambda X, cell: np.logical_and.reduce([X[f + "b"] == v for f, v in cell])
surv = []
for cell in cells:
    m = mask(dev, cell)
    if m.sum() >= 25 and (dev.r2[m] > 0).mean() >= 0.70:
        surv.append((cell, int(m.sum()), (dev.r2[m] > 0).mean()))
L = [f"trades {len(F)}; 2R win rate DEV {(dev.r2 > 0).mean():.1%} TEST {(test.r2 > 0).mean():.1%}; cells searched {len(cells)}; DEV survivors (n>=25, win>=70%) {len(surv)}"]
alpha = 0.05 / max(len(surv), 1); passes = 0
for cell, n, w in sorted(surv, key=lambda x: -x[2]):
    m = mask(test, cell); nt = int(m.sum()); wt = (test.r2[m] > 0).mean() if nt else np.nan; mr = test.r2[m].mean() if nt else np.nan
    p = binom.sf(int(round(wt * nt)) - 1, nt, 0.40) if nt else 1.0
    ok = nt >= 15 and wt >= 0.70 and mr > 0 and p <= alpha; passes += ok
    L.append(f"  {' & '.join(f'{f}={v}' for f, v in cell)}: DEV n {n} win {w:.0%} | TEST n {nt} win {wt:.0%} meanR {mr:+.2f} P {p:.3f} -> {'PASS' if ok else 'fail'}")
L.append(f"RESULT: {passes} of {len(surv)} DEV 70% cells hold 70% on TEST")
print("\n".join(L)); open("SEVENTY_OUTPUT.txt", "w").write("\n".join(L) + "\n")
