"""Limit-order retest entry for the NY box. Rules: PREREG_BOX_LIMIT.md (hashed before this ran)."""
import numpy as np
import pandas as pd
from ny_box_reel import load, sma_trend

rng = np.random.default_rng(20261208)
COSTS = {"NQ": 1.0, "ES": 0.75, "GC": 0.32, "SI": 0.008}
TICK = {"NQ": 0.25, "ES": 0.25, "GC": 0.1, "SI": 0.005}


def signals(d, trend):
    tri, trup = trend.index.values, (trend.f > trend.s).to_numpy()
    out = []
    for day, g in d.groupby(d.index.date):
        if pd.Timestamp(day).weekday() >= 5:
            continue
        hm = g.index.hour * 60 + g.index.minute
        box = g[(hm >= 540) & (hm < 570)]
        if len(box) < 25:
            continue
        hi, lo = box.high.max(), box.low.min()
        s = g[(hm >= 570) & (hm < 960)]
        if hi <= lo or len(s) < 300:
            continue
        for t0, c in s.close.resample("5min", label="left", closed="left").last().dropna().items():
            tend = t0 + pd.Timedelta(minutes=5)
            if tend.hour * 60 + tend.minute > 630:
                break
            side = 1 if c > hi else (-1 if c < lo else 0)
            if side == 0:
                continue
            ti = np.searchsorted(tri, tend.to_datetime64(), side="right") - 1
            if ti >= 0 and trup[ti] == (side == 1):
                out.append((pd.Timestamp(day), side, tend, c, hi, lo, s))
            break
    return out


def exit_pnl(a, side, px, stop, tgt, first_bar_target=True):
    H, L, C = a.high.to_numpy(), a.low.to_numpy(), a.close.to_numpy()
    hs = (L <= stop) if side == 1 else (H >= stop)
    ht = (H >= tgt) if side == 1 else (L <= tgt)
    if not first_bar_target and len(ht):
        ht[0] = False
    i_s = hs.argmax() if hs.any() else 10**9
    i_t = ht.argmax() if ht.any() else 10**9
    if i_s == i_t == 10**9:
        return side * (C[-1] - px)
    return (stop - px) * side if i_s <= i_t else (tgt - px) * side


def run(sigs, cost, tick, mode, k=3.0):
    rows = []
    for day, side, tend, c, hi, lo, s in sigs:
        a = s[s.index >= tend]
        if mode == "MKT":
            stop = lo if side == 1 else hi
            risk = abs(c - stop)
            pnl = exit_pnl(a, side, c, stop, c + side * k * risk)
            rows.append((day, 1, risk, (pnl - cost) / risk)); continue
        edge = hi if side == 1 else lo
        stop = lo if side == 1 else hi
        lim = edge if mode.startswith("L1") else (c + edge) / 2
        thr = 0.0 if mode == "L1touch" else tick
        endm = 960 if mode == "L1to16" else 720
        hm = a.index.hour * 60 + a.index.minute
        w = a[hm < endm]
        hit = (w.low.to_numpy() < lim - thr + 1e-12) if side == 1 else (w.high.to_numpy() > lim + thr - 1e-12)
        if thr == 0:
            hit = (w.low.to_numpy() <= lim) if side == 1 else (w.high.to_numpy() >= lim)
        if not hit.any():
            rows.append((day, 0, np.nan, np.nan)); continue
        i = hit.argmax()
        risk = abs(lim - stop)
        pnl = exit_pnl(a.iloc[i:], side, lim, stop, lim + side * k * risk, first_bar_target=False)
        rows.append((day, 1, risk, (pnl - cost) / risk))
    return pd.DataFrame(rows, columns=["day", "filled", "risk", "r"])


def stats(t, test_only=False):
    f = t[t.filled == 1]
    if test_only:
        f = f[f.day >= "2023-01-01"]; yrs = (pd.Timestamp("2026-09-25") - pd.Timestamp("2023-01-01")).days / 365.25
    else:
        yrs = (t.day.max() - t.day.min()).days / 365.25
    r = f.r.to_numpy()
    p = (rng.choice(r, (5000, len(r))).mean(1) <= 0).mean()
    return len(r), r.mean(), r.sum() / yrs, (r - 0.10).sum() / yrs, p, (r > 0).mean()


def line(name, t, b=None):
    n, m, ry, rys, p, w = stats(t)
    _, _, ryT, _, _, _ = stats(t, True)
    fill = t.filled.mean()
    return (n, ry, ryT, rys, p), (f"{name:10s} fill {fill:5.1%} n {n:4d} wins {w:5.1%} meanR {m:+.3f} R/yr {ry:+6.1f} "
                                  f"TEST R/yr {ryT:+6.1f} R/yr@+0.10 {rys:+6.1f} P {p:.4f}")


def main():
    L = []
    for m in ["NQ", "ES", "GC", "SI"]:
        d = load(m); sig = signals(d, sma_trend(d))
        base, bl = line(f"{m} MKT", run(sig, COSTS[m], TICK[m], "MKT")); L.append(bl)
        modes = ["L1", "L2", "L1touch", "L1to16"] if m == "NQ" else ["L1"]
        for mode in modes:
            t = run(sig, COSTS[m], TICK[m], mode)
            v, txt = line(f"{m} {mode}", t); L.append(txt)
            if m == "NQ" and mode == "L1":
                ok = v[1] >= base[1] and v[2] >= base[2] and v[4] <= 0.05 and v[3] >= base[3]
                L.append(f"PRIMARY NQ L1 vs MKT: {'PASS' if ok else 'NOT SHOWN'}")
                mk = run(sig, COSTS[m], TICK[m], "MKT").set_index("day").r
                miss = t[t.filled == 0].day
                L.append(f"   adverse selection: MKT R on L1-missed days {mk.loc[miss].mean():+.3f} (n {len(miss)}), "
                         f"on L1-filled days {mk.drop(miss).mean():+.3f}")
                t.to_csv("BOX_LIMIT_NQ_L1_TRADES.csv", index=False)
        print("\n".join(L[-len(modes) - 1:]), flush=True)
    open("BOX_LIMIT_OUTPUT.txt", "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
