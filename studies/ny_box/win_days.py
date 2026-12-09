"""Which days does the NQ box win more? Rules: PREREG_WIN_DAYS.md (hashed before this ran)."""
import numpy as np, pandas as pd
from ny_box_reel import load, sma_trend
from box_limit import signals, run

rng = np.random.default_rng(20261208)
d = load("NQ")
hm = d.index.hour * 60 + d.index.minute
rth = d[(hm >= 570) & (hm < 960)]
g = rth.groupby(rth.index.date)
D = pd.DataFrame({"o": g.open.first(), "c": g.close.last(), "h": g.high.max(), "l": g.low.min()})
D.index = pd.to_datetime(D.index)
D["atr"] = (D.h - D.l).rolling(14).mean().shift(1)
D["pc"], D["po"] = D.c.shift(1), D.o.shift(1)
D["sma20"] = D.c.rolling(20).mean().shift(1)
D["regime"] = D.atr / D.atr.rolling(100).median()
sig = signals(d, sma_trend(d))
res = run(sig, 1.0, 0.25, "MKT")
rows = []
for (day, side, tend, c, hi, lo, s), r in zip(sig, res.r):
    x = D.loc[day]
    dl = day.tz_localize("America/New_York")
    on = d.iloc[d.index.searchsorted(dl - pd.Timedelta(hours=6)):d.index.searchsorted(dl + pd.Timedelta(hours=9))]
    rows.append(dict(day=day, r=r, F1=(hi - lo) / x.atr, F2=(on.high.max() - on.low.min()) / x.atr,
                     F3=side * (x.o - x.pc) / x.atr, F4=side * (x.pc - x.po) / x.atr,
                     F5=(tend.hour * 60 + tend.minute) - 570, F6=abs(c - (hi if side == 1 else lo)) / (hi - lo),
                     F7=day.dayofweek, F8=float((x.pc > x.sma20) == (side == 1)), F9=x.regime, F10=side * (c - x.o) / x.atr))
T = pd.DataFrame(rows).dropna()
dev, test = T[T.day < "2023-01-01"], T[T.day >= "2023-01-01"]
L = [f"trades {len(T)} (dropped for missing features {len(rows) - len(T)}); DEV {len(dev)} mean {dev.r.mean():+.3f}; TEST {len(test)} mean {test.r.mean():+.3f}", ""]


def buckets(f, X, cuts):
    if f in ("F7", "F8"):
        return X[f].astype(int)
    return np.digitize(X[f], cuts)


best = None
L.append("feature | DEV buckets (mean R, n) | DEV P(worst<rest) | TEST same buckets")
for f in [f"F{i}" for i in range(1, 11)]:
    cuts = None if f in ("F7", "F8") else np.quantile(dev[f], [1 / 3, 2 / 3])
    bd, bt = buckets(f, dev, cuts), buckets(f, test, cuts)
    md = dev.groupby(bd).r.agg(["mean", "size"]); mt = test.groupby(bt).r.agg(["mean", "size"])
    w = md["mean"].idxmin(); nw = int(md.loc[w, "size"])
    perm = rng.choice(dev.r.to_numpy(), (5000, nw)).mean(1)
    p = (perm <= md.loc[w, "mean"]).mean()
    spread = md["mean"].max() - md["mean"].min()
    fmt = lambda m: " ".join(f"{k}:{v['mean']:+.2f}({int(v['size'])})" for k, v in m.iterrows())
    L.append(f"{f} | {fmt(md)} | P {p:.3f} worst={w} | {fmt(mt)}")
    if best is None or (p, -spread) < (best[1], -best[2]):
        best = (f, p, spread, w, cuts)
f, p, spread, w, cuts = best
L.append(f"\nPICKED on DEV: skip {f} bucket {w} (DEV P {p:.3f}, spread {spread:+.2f})" + (f", cut-points {np.round(cuts, 3).tolist()}" if cuts is not None else ""))
bt = buckets(f, test, cuts)
kept = test[bt != w]
gain = kept.r.mean() - test.r.mean()
yrs = (test.day.max() - test.day.min()).days / 365.25
perm = np.array([rng.choice(test.r.to_numpy(), len(kept), replace=False).mean() for _ in range(5000)])
pt = (perm >= kept.r.mean()).mean()
ok = gain >= 0.05 and pt <= 0.05 and kept.r.sum() / yrs >= test.r.sum() / yrs - 1
L.append(f"TEST: kept {len(kept)}/{len(test)}, mean R kept {kept.r.mean():+.3f} vs all {test.r.mean():+.3f} (gain {gain:+.3f}), "
         f"perm P {pt:.3f}, R/yr kept {kept.r.sum()/yrs:+.1f} vs all {test.r.sum()/yrs:+.1f} -> {'PASS' if ok else 'NOT SHOWN'}")
print("\n".join(L)); open("WIN_DAYS_OUTPUT.txt", "w").write("\n".join(L) + "\n")
T.to_csv("WIN_DAYS_FEATURES.csv", index=False)
