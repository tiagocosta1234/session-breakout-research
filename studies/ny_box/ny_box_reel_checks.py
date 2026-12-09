"""Sanity checks on ny_box_reel NQ primary: side split, random-side P, account sim (descriptive, after the primary look)."""
import numpy as np, pandas as pd
from ny_box_reel import load, sma_trend, trades
rng = np.random.default_rng(7)
d = load("NQ"); tr = sma_trend(d)
t = pd.read_csv("NY_BOX_REEL_NQ_TRADES.csv", parse_dates=["day"])
out = []
for s, g in t.groupby("side"):
    out.append(f"side {s:+d}: n {len(g)}, mean R {g.r.mean():+.3f}")
# random side: same days/entries, flip direction randomly -> need re-sim; approximate with opposite-side run
u = trades(d, tr, 1.0, use_filter=False)
opp = []  # counter-trend trades only = what filter rejects
f = set(t.day)
rej = u[~u.day.isin(f)]
out.append(f"filter-rejected (counter-trend) trades: n {len(rej)}, mean R {rej.r.mean():+.3f}")
out.append(f"unfiltered longs {u[u.side==1].r.mean():+.3f} (n {(u.side==1).sum()}), shorts {u[u.side==-1].r.mean():+.3f} (n {(u.side==-1).sum()})")
# 25K account sim on MNQ: $2/pt, fees $1.22 RT + 1 tick slip each side ($1) per contract
def sim(N, start):
    bal, hw, thr, lock = 0.0, 0.0, -1000.0, False
    days = t.iloc[start:]
    prof_days = []
    for _, r in days.iterrows():
        pts = r.r_gross * r.risk
        worst = -r.risk if r.r_gross > -1 else pts
        if bal + N*(min(pts, 0) if r.r_gross < 0 else 0)*2 <= thr and r.r_gross < 0:
            return "blown", len(prof_days)
        pnl = N*(pts*2 - 3.22)
        pnl = max(pnl, -500)  # DLL soft cap
        bal += pnl; prof_days.append(pnl)
        if bal <= thr: return "blown", len(prof_days)
        if not lock:
            hw = max(hw, bal); thr = hw - 1000
            if hw >= 1100: thr, lock = 100, True
        best = max(prof_days)
        if bal >= 1250 and best <= 0.15*bal: return "paid", len(prof_days)
    return "open", len(prof_days)
for N in (1, 2, 3):
    res = [sim(N, s) for s in range(0, len(t)-200, 5)]
    paid = [n for r, n in res if r == "paid"]; blown = sum(r == "blown" for r, _ in res)
    out.append(f"25K account, {N} MNQ (~${N*105} risk): P(target) {len(paid)/len(res):.0%}, blown {blown/len(res):.0%}, median trades to target {np.median(paid) if paid else float('nan'):.0f}")
print("\n".join(out)); open("NY_BOX_REEL_CHECKS_OUTPUT.txt","w").write("\n".join(out)+"\n")
