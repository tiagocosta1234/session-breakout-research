"""NY box at 1R and 0.5R + direction filters on NQ/ES/GC/SI. Rules: PREREG_ONE_R_DIRECTION.md + Amendment 1
(hashed 2026-12-09 01:45 UTC before any result was seen)."""
import numpy as np, pandas as pd
from ny_box_reel import load, sma_trend
from box_limit import signals, exit_pnl
rng = np.random.default_rng(20261209)
COST = {"NQ": 1.0, "ES": 0.75, "GC": 0.32, "SI": 0.008}
PAIR = {"NQ": "ES", "ES": "NQ", "GC": "SI", "SI": "GC"}
F = [f"D{i}" for i in range(1, 10)]


def day_tables(d):
    hm = d.index.hour * 60 + d.index.minute
    rth = d[(hm >= 570) & (hm < 960)]
    dc = rth.close.groupby(rth.index.date).last(); do = rth.open.groupby(rth.index.date).first()
    bx = d[(hm >= 540) & (hm < 570)]
    g = bx.groupby(bx.index.date)
    box = pd.DataFrame({"o": g.open.first(), "c": g.close.last(), "hi": g.high.max(), "lo": g.low.min(), "n": g.size()})
    for x in (dc, do, box):
        x.index = pd.to_datetime(x.index)
    return dc, do, box


def build(m, d, pair_d):
    sig = signals(d, sma_trend(d))
    dc, do, box = day_tables(d)
    sma20, sma50 = dc.rolling(20).mean(), dc.rolling(50).mean()
    h = d.close.resample("1h", label="left", closed="left").last().dropna()
    h1 = pd.DataFrame({"up": h.rolling(50).mean() > h.rolling(200).mean(), "ok": h.rolling(200).mean().notna()})
    h1 = h1[h1.ok]; h1.index = h1.index + pd.Timedelta(hours=1)
    gday = (d.index + pd.Timedelta(hours=6)).date
    vw = (d.close.groupby(gday).cumsum() / (d.close.groupby(gday).cumcount() + 1)).to_numpy()
    di = d.index.values
    _, _, pbox = day_tables(pair_d); pc = pair_d.close; pi = pc.index.values
    rows = []
    for day, side, tend, c, hi, lo, s in sig:
        stop = lo if side == 1 else hi; risk = abs(c - stop)
        if risk <= 0: continue
        a = s[s.index >= tend]
        r = {("r0_5" if k == 0.5 else f"r{k}"): (exit_pnl(a, side, c, stop, c + side * k * risk) - COST[m]) / risk for k in (0.5, 1, 3)}
        f = {}
        prev = dc.index[dc.index < day]
        if len(prev):
            p = prev[-1]
            f["D1"] = (np.sign(dc[p] - sma20[p]) == side) if not np.isnan(sma20[p]) else np.nan
            f["D2"] = np.sign(do.get(day, np.nan) - dc[p]) == side
            f["D3"] = np.sign(dc[p] - do[p]) == side
            f["D8"] = (np.sign(dc[p] - sma50[p]) == side) if not np.isnan(sma50[p]) else np.nan
        j = np.searchsorted(di, tend.to_datetime64()) - 1
        f["D4"] = np.sign(c - vw[j]) == side if j >= 0 else np.nan
        i = np.searchsorted(h1.index.values, tend.to_datetime64(), side="right") - 1
        f["D5"] = (bool(h1.up.iloc[i]) == (side == 1)) if i >= 0 else np.nan
        if day in pbox.index and pbox.n[day] >= 25:
            k = np.searchsorted(pi, (tend - pd.Timedelta(minutes=1)).to_datetime64(), side="right") - 1
            x = pc.iloc[k] if k >= 0 else np.nan
            f["D6"] = (x > pbox.hi[day]) if side == 1 else (x < pbox.lo[day])
        else:
            f["D6"] = np.nan
        f["D7"] = np.sign(box.c[day] - box.o[day]) == side if day in box.index else np.nan
        cdl = s[(s.index >= tend - pd.Timedelta(minutes=5)) & (s.index < tend)]
        rg = cdl.high.max() - cdl.low.min(); body = cdl.close.iloc[-1] - cdl.open.iloc[0]
        f["D9"] = bool(np.sign(body) == side and rg > 0 and abs(body) >= 0.6 * rg)
        rows.append(dict(day=day, side=side, **r, **f))
    return pd.DataFrame(rows)


data = {m: load(m) for m in COST}
L = []
for m in COST:
    t = build(m, data[m], data[PAIR[m]])
    t.to_csv(f"ONE_R_DIRECTION_{m}_TRADES.csv", index=False)
    dev = t[t.day < "2023-01-01"]; ts = t[t.day >= "2023-01-01"]
    L.append(f"\n{m}: DEV n {len(dev)}, TEST n {len(ts)} | base win/R  0.5R {(dev.r0_5 > 0).mean():.0%} {dev.r0_5.mean():+.3f} / {(ts.r0_5 > 0).mean():.0%} {ts.r0_5.mean():+.3f}"
             f" | 1R {(dev.r1 > 0).mean():.0%} {dev.r1.mean():+.3f} / {(ts.r1 > 0).mean():.0%} {ts.r1.mean():+.3f} | 3R {dev.r3.mean():+.3f} / {ts.r3.mean():+.3f}  (DEV / TEST)")
    for col, lab in (("r1", "1R"), ("r0_5", "0.5R")):
        elig = {}
        for f in F:
            kd = dev[dev[f] == True]; kt = ts[ts[f] == True]
            L.append(f"   {lab:4s} {f}: DEV keep {len(kd)/len(dev):4.0%} win {(kd[col] > 0).mean():5.1%} R {kd[col].mean():+.3f} | "
                     f"TEST keep {len(kt)/len(ts):4.0%} win {(kt[col] > 0).mean():5.1%} R {kt[col].mean():+.3f}")
            if len(kd) >= 0.4 * len(dev) and kd[col].mean() >= dev[col].mean() + 0.03:
                elig[f] = kd[col].mean()
        if not elig:
            L.append(f"   {m} {lab}: no eligible DEV filter -> NOT SHOWN"); continue
        pick = max(elig, key=elig.get); kt = ts[ts[pick] == True]
        perm = np.array([rng.choice(ts[col].to_numpy(), len(kt), replace=False).mean() for _ in range(10000)])
        p = (perm >= kt[col].mean()).mean()
        h = kt.day < "2025-01-01"; hb = ts.day < "2025-01-01"
        a = kt[h][col].mean() > ts[hb][col].mean(); b = kt[~h][col].mean() > ts[~hb][col].mean()
        ok = kt[col].mean() > 0 and kt[col].mean() >= ts[col].mean() + 0.05 and p <= 0.00625 and a and b
        L.append(f"   {m} {lab} DEV pick {pick}: TEST kept {len(kt)}/{len(ts)}, win {(kt[col] > 0).mean():.1%} vs {(ts[col] > 0).mean():.1%}, "
                 f"R {kt[col].mean():+.3f} vs {ts[col].mean():+.3f}, perm P {p:.4f}, 2023-24 {a}, 2025-26 {b} -> {'SHOWN' if ok else 'NOT SHOWN'}")
    print("\n".join(L[-22:]), flush=True)
open("ONE_R_DIRECTION_OUTPUT.txt", "w").write("\n".join(L) + "\n")
