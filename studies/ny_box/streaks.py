"""Streak / equity-curve filters. Rules: PREREG_STREAKS.md (hashed before this ran)."""
import numpy as np, pandas as pd
t = pd.read_csv("NY_BOX_REEL_NQ_TRADES.csv", parse_dates=["day"]).sort_values("day").reset_index(drop=True)
r = t.r.to_numpy(); n = len(t)
won = np.r_[np.nan, (r[:-1] > 0).astype(float)]
ls = np.zeros(n); ws = np.zeros(n)
for i in range(1, n):
    ls[i] = ls[i-1] + 1 if r[i-1] <= 0 else 0
    ws[i] = ws[i-1] + 1 if r[i-1] > 0 else 0
roll = lambda k: pd.Series(r).shift(1).rolling(k).mean().to_numpy()
m10, m20 = roll(10), roll(20)
bd = pd.Series(pd.bdate_range(t.day.min(), t.day.max()))
pos = {d: i for i, d in enumerate(bd)}
idx = np.array([pos.get(d, -9) for d in t.day])
b2b = np.r_[False, (idx[1:] - idx[:-1]) == 1]
same_lost = np.r_[False, (t.side.to_numpy()[1:] == t.side.to_numpy()[:-1]) & (r[:-1] <= 0)]
SKIP = {"R1 prev won": won == 1, "R2 prev lost": won == 0, "R3 lstreak>=3": ls >= 3, "R4 lstreak>=5": ls >= 5,
        "R5 last10<=0": m10 <= 0, "R6 last10>0": m10 > 0, "R7 last20<0": m20 < 0, "R8 same side lost": same_lost,
        "R9 back-to-back": b2b, "R10 wstreak>=2": ws >= 2}
dev = (t.day < "2023-01-01").to_numpy(); test = ~dev
rng = np.random.default_rng(20261208)
L = []
def st(mask, keep):
    x = r[mask & keep]; return len(x), (x > 0).mean(), x.mean()
for name, per in (("DEV", dev), ("TEST", test)):
    nb, wb, mb = st(per, np.ones(n, bool))
    L.append(f"{name} base: n {nb}, win {wb:.1%}, mean R {mb:+.3f}")
    for k, s in SKIP.items():
        nk, wk, mk = st(per, ~s)
        L.append(f"   {k:18s} keep {nk:4d} ({nk/nb:4.0%}) win {wk:5.1%} mean R {mk:+.3f} ({mk-mb:+.3f})")
nb, wb, mb = st(dev, np.ones(n, bool))
elig = {k: st(dev, ~s) for k, s in SKIP.items() if st(dev, ~s)[0] >= 0.5 * nb and st(dev, ~s)[2] >= mb + 0.05}
if not elig:
    L.append("DEV: no eligible rule -> NOT SHOWN")
else:
    pick = max(elig, key=lambda k: (elig[k][2], elig[k][1])); L.append(f"DEV pick: {pick}")
    keep = ~SKIP[pick]
    nT, wT, mT = st(test, np.ones(n, bool)); nk, wk, mk = st(test, keep)
    rt = r[test]; kk = keep[test].sum()
    perm = np.array([rng.choice(rt, kk, replace=False).mean() for _ in range(10000)])
    p = (perm >= mk).mean()
    h1 = (t.day < "2025-01-01").to_numpy()
    a = r[test & h1 & keep].mean() > r[test & h1].mean(); b = r[test & ~h1 & keep].mean() > r[test & ~h1].mean()
    ok = mk >= mT + 0.05 and wk >= wT and p <= 0.05 and a and b
    L.append(f"TEST {pick}: kept {nk}/{nT}, win {wk:.1%} vs {wT:.1%}, mean R {mk:+.3f} vs {mT:+.3f}, perm P {p:.3f}, "
             f"2023-24 better {a}, 2025-26 better {b} -> {'SHOWN' if ok else 'NOT SHOWN'}")
txt = "\n".join(L); print(txt); open("STREAKS_OUTPUT.txt", "w").write(txt + "\n")
