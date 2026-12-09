"""A breakout per session, fixed grid. Rules: PREREG_SESSION_BREAKOUTS.md (hashed 2026-12-09 01:23 UTC before this ran)."""
import itertools, numpy as np, pandas as pd
from ny_box_reel import load, sma_trend
rng = np.random.default_rng(20261209)
COST = 1.0
SESS = {"LDN": ("Europe/London", 480, 990), "TKY": ("Asia/Tokyo", 540, 900)}
GRID = list(itertools.product((15, 30, 60), (1, 5, 15), (True, False), ("side", "mid"), (2.0, 3.0)))


def sim(H, L, C, side, px, stop, tgt):
    hs = (L <= stop) if side == 1 else (H >= stop)
    ht = (H >= tgt) if side == 1 else (L <= tgt)
    i_s = hs.argmax() if hs.any() else 10**9
    i_t = ht.argmax() if ht.any() else 10**9
    if i_s == i_t == 10**9:
        return side * (C[-1] - px)
    return (stop - px) * side if i_s <= i_t else (tgt - px) * side


def run(d, tr, sess):
    tz, op, cl = SESS[sess]
    d = d.tz_convert(tz); tri = tr.index.tz_convert(tz).values; trup = (tr.f > tr.s).to_numpy()
    rows = {g: [] for g in GRID}
    for day, g in d.groupby(d.index.date):
        if pd.Timestamp(day).weekday() >= 5: continue
        hm = g.index.hour * 60 + g.index.minute
        s = g[(hm >= op) & (hm < cl)]
        if len(s) < 0.75 * (cl - op): continue
        H, L, C = s.high.to_numpy(), s.low.to_numpy(), s.close.to_numpy()
        for bl in (15, 30, 60):
            box = g[(hm >= op - bl) & (hm < op)]
            if len(box) < 0.8 * bl: continue
            hi, lo = box.high.max(), box.low.min()
            if hi <= lo: continue
            for sb in (1, 5, 15):
                cs = s.close.iloc[:60].resample(f"{sb}min", label="left", closed="left").last().dropna() if sb > 1 else s.close.iloc[:60]
                ent = None
                for t0, c in cs.items():
                    tend = t0 + pd.Timedelta(minutes=sb)
                    if (tend.hour * 60 + tend.minute) > op + 60: break
                    side = 1 if c > hi else (-1 if c < lo else 0)
                    if side: ent = (tend, side, c); break
                if ent is None: continue
                tend, side, px = ent
                k0 = np.searchsorted(s.index.values, tend.to_datetime64())
                ti = np.searchsorted(tri, tend.to_datetime64(), side="right") - 1
                agree = ti >= 0 and trup[ti] == (side == 1)
                for st in ("side", "mid"):
                    stop = (lo if side == 1 else hi) if st == "side" else (hi + lo) / 2
                    risk = abs(px - stop)
                    if risk <= 0: continue
                    for k in (2.0, 3.0):
                        pnl = sim(H[k0:], L[k0:], C[k0:], side, px, stop, px + side * k * risk)
                        r = (pnl - COST) / risk
                        for tf in (True, False):
                            if tf and not agree: continue
                            rows[(bl, sb, tf, st, k)].append((pd.Timestamp(day), r))
    return {g: pd.DataFrame(v, columns=["day", "r"]) for g, v in rows.items()}


def bp(x):
    return (rng.choice(x, (4000, len(x))).mean(1) <= 0).mean() if len(x) else 1.0


d = load("NQ"); tr = sma_trend(d)
L = []
for sess in ("LDN", "TKY"):
    res = run(d, tr, sess)
    tab = []
    for g, t in res.items():
        dv = t[t.day < "2023-01-01"].r.to_numpy(); ts = t[t.day >= "2023-01-01"]
        tab.append((g, len(dv), dv.mean() if len(dv) else np.nan, bp(dv), ts))
    elig = [x for x in tab if x[1] >= 300 and x[3] <= 0.05]
    top = sorted(tab, key=lambda x: -np.nan_to_num(x[2], nan=-9))[:5]
    L.append(f"{sess}: {len(GRID)} variants; DEV eligible {len(elig)}")
    for g, n, m, p, ts in top:
        L.append(f"   DEV top {g}: DEV n {n} mean R {m:+.3f} P {p:.3f} | TEST n {len(ts)} mean R {ts.r.mean():+.3f} win {(ts.r > 0).mean():.0%}")
    if not elig:
        L.append(f"   {sess}: no eligible DEV variant -> NOT SHOWN"); print("\n".join(L[-7:]), flush=True); continue
    g, n, m, p, ts = max(elig, key=lambda x: x[2])
    tr_ = ts.r.to_numpy(); pt = bp(tr_)
    a = ts[ts.day < "2025-01-01"].r.mean(); b = ts[ts.day >= "2025-01-01"].r.mean()
    ok = tr_.mean() >= 0.10 and pt <= 0.005 and a > 0 and b > 0
    L.append(f"   PICK {g}: TEST n {len(tr_)} mean R {tr_.mean():+.3f} win {(tr_ > 0).mean():.1%} P {pt:.4f} 2023-24 {a:+.3f} 2025-26 {b:+.3f} -> {'SHOWN' if ok else 'NOT SHOWN'}")
    print("\n".join(L[-8:]), flush=True)
open("SESSION_BREAKOUTS_OUTPUT.txt", "w").write("\n".join(L) + "\n")
