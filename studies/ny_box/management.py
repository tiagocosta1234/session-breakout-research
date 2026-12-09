"""Trade management variants for the NQ box. Rules: PREREG_MANAGEMENT.md (hashed before this ran)."""
import numpy as np, pandas as pd
from ny_box_reel import load, sma_trend
from box_limit import signals

rng = np.random.default_rng(20261208)


def sim(a, side, px, risk, mode, k=3.0):
    H, L, C = a.high.to_numpy(), a.low.to_numpy(), a.close.to_numpy()
    fh = (H - px) if side == 1 else (px - L)      # best favourable excursion in the bar
    fl = (L - px) if side == 1 else (px - H)      # worst adverse excursion in the bar
    fc = side * (C - px)
    stop, pos, bank, part = -risk, 1.0, 0.0, False
    pl = {"M1": 1.0, "M2": 1.5}.get(mode)
    best, trail_on = -np.inf, False
    for i in range(len(H)):
        if fl[i] <= stop:
            return bank + pos * stop
        if pl and not part and fh[i] >= pl * risk:
            bank += 0.5 * pl * risk; pos = 0.5; part = True; stop = 0.0
            continue
        if fh[i] >= k * risk:
            return bank + pos * k * risk
        if mode == "M3":
            best = max(best, fc[i])
            if fh[i] >= risk: trail_on = True
            if trail_on: stop = max(stop, best - risk)
    return bank + pos * fc[-1]


def trades(m, cost):
    d = load(m); out = []
    for day, side, tend, c, hi, lo, s in signals(d, sma_trend(d)):
        stop = lo if side == 1 else hi; risk = abs(c - stop)
        if risk <= 0: continue
        a = s[s.index >= tend]
        row = {"day": day}
        for mode in ("BASE", "M1", "M2", "M3"):
            cst = cost * (1.25 if mode in ("M1", "M2") else 1.0)
            row[mode] = (sim(a, side, c, risk, mode) - cst) / risk
        out.append(row)
    return pd.DataFrame(out)


L = []
nq = trades("NQ", 1.0)
dev, test = nq[nq.day < "2023-01-01"], nq[nq.day >= "2023-01-01"]
for name, X in (("NQ DEV", dev), ("NQ TEST", test)):
    L.append(name + ": " + " | ".join(f"{mo} win {(X[mo] > 0).mean():.1%} R {X[mo].mean():+.3f}" for mo in ("BASE", "M1", "M2", "M3")))
bw = (dev.BASE > 0).mean()
cands = [mo for mo in ("M1", "M2", "M3") if (dev[mo] > 0).mean() >= bw + 0.05]
pick = max(cands, key=lambda mo: dev[mo].sum()) if cands else None
L.append(f"DEV pick: {pick} (candidates with win >= base+5pts: {cands})")
es = trades("ES", 0.75)
L.append("ES (all years): " + " | ".join(f"{mo} win {(es[mo] > 0).mean():.1%} R {es[mo].mean():+.3f}" for mo in ("BASE", "M1", "M2", "M3")))
if pick:
    diff = (test[pick] - test.BASE).to_numpy()
    p = (rng.choice(diff, (5000, len(diff))).mean(1) < -0.05).mean()
    ok = ((test[pick] > 0).mean() >= (test.BASE > 0).mean() + 0.05 and test[pick].mean() >= test.BASE.mean() - 0.01
          and p <= 0.10 and es[pick].mean() >= es.BASE.mean() - 0.01)
    L.append(f"TEST {pick}: win {(test[pick] > 0).mean():.1%} vs {(test.BASE > 0).mean():.1%}, R {test[pick].mean():+.3f} vs {test.BASE.mean():+.3f}, "
             f"P(loss>0.05R) {p:.3f}, ES {es[pick].mean():+.3f} vs {es.BASE.mean():+.3f} -> {'PASS' if ok else 'NOT SHOWN'}")
print("\n".join(L)); open("MANAGEMENT_OUTPUT.txt", "w").write("\n".join(L) + "\n")
