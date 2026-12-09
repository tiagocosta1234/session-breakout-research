"""Narrow-box filter replication. Rules: PREREG_NARROW_BOX.md (hashed before this ran)."""
import numpy as np, pandas as pd
from ny_box_reel import load, sma_trend
from box_limit import signals, run, COSTS, TICK

CUT = 0.1122
rng = np.random.default_rng(20261208)


def market(m):
    d = load(m)
    hm = d.index.hour * 60 + d.index.minute
    rth = d[(hm >= 570) & (hm < 960)]
    g = rth.groupby(rth.index.date)
    atr = (g.high.max() - g.low.min()).rolling(14).mean().shift(1)
    atr.index = pd.to_datetime(atr.index)
    sig = signals(d, sma_trend(d))
    res = run(sig, COSTS[m], TICK[m], "MKT")
    res["w"] = [(hi - lo) / atr.get(day, np.nan) for day, side, tend, c, hi, lo, s in sig]
    res["m"] = m
    return res.dropna(subset=["w", "r"])


L = []
all_ = []
for m in ["ES", "GC", "SI", "NQ"]:
    t = market(m); all_.append(t)
    k = t[t.w < CUT]
    L.append(f"{m}{' (in-sample, reference)' if m == 'NQ' else ''}: all n {len(t)} wins {(t.r > 0).mean():.1%} R {t.r.mean():+.3f} | "
             f"narrow n {len(k)} ({len(k)/len(t):.0%}) wins {(k.r > 0).mean():.1%} R {k.r.mean():+.3f}")
P = pd.concat([a for a in all_ if a.m.iloc[0] != "NQ"])
K = P[P.w < CUT]
perm = []
for _ in range(5000):
    perm.append(np.concatenate([rng.choice(g.r.to_numpy(), int((g.w < CUT).sum()), replace=False) for _, g in P.groupby("m")]).mean())
p = (np.array(perm) >= K.r.mean()).mean()
dR, dW = K.r.mean() - P.r.mean(), (K.r > 0).mean() - (P.r > 0).mean()
ok = dR >= 0.10 and dW >= 0.03 and p <= 0.05 and K.r.mean() > 0
L.append(f"POOLED ES+GC+SI: all n {len(P)} wins {(P.r > 0).mean():.1%} R {P.r.mean():+.3f}; narrow n {len(K)} wins {(K.r > 0).mean():.1%} "
         f"R {K.r.mean():+.3f}; dR {dR:+.3f} dWin {dW:+.1%} perm P {p:.4f} -> {'PASS' if ok else 'NOT SHOWN'}")
yrs = K.groupby(pd.to_datetime(K.day).dt.year).r.mean()
L.append("   pooled narrow by year: " + " ".join(f"{y}:{v:+.2f}" for y, v in yrs.items()))
print("\n".join(L)); open("NARROW_BOX_OUTPUT.txt", "w").write("\n".join(L) + "\n")
