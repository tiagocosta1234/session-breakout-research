"""Second NQ stream candidates. Rules: PREREG_SECOND_EDGE.md (hashed before this ran)."""
import numpy as np
import pandas as pd
from ny_box_reel import load, sma_trend

rng = np.random.default_rng(20261208)
COST = {"NQ": 1.0, "ES": 0.75}


def exit_(a, side, px, stop, tgt):
    """a starts at the bar AFTER entry. Returns (pnl, exit_time)."""
    H, L = a.high.to_numpy(), a.low.to_numpy()
    hs = (L <= stop) if side == 1 else (H >= stop)
    ht = (H >= tgt) if side == 1 else (L <= tgt)
    i_s = hs.argmax() if hs.any() else 10**9
    i_t = ht.argmax() if ht.any() else 10**9
    if i_s == i_t == 10**9:
        return side * (a.close.iloc[-1] - px), a.index[-1]
    if i_s <= i_t:
        return (stop - px) * side, a.index[i_s]
    return (tgt - px) * side, a.index[i_t]


def c5(s):
    x = s.close.resample("5min", label="left", closed="left").last().dropna()
    x.index = x.index + pd.Timedelta(minutes=5)  # index = candle close time
    return x


def trade(s, tend, side, px, stop, cost, k=3.0):
    risk = abs(px - stop)
    if risk <= 0:
        return None
    pnl, te = exit_(s[s.index >= tend], side, px, stop, px + side * k * risk)
    return (pnl - cost) / risk, te, pnl < 0 and abs(pnl + risk) < 1e-9


def run(m):
    d = load(m); tr = sma_trend(d)
    tri, trup = tr.index.values, (tr.f > tr.s).to_numpy()
    up = lambda t: (lambda i: None if i < 0 else bool(trup[i]))(np.searchsorted(tri, t.to_datetime64(), side="right") - 1)
    rows = {"BASE": [], "H1": [], "H2": [], "H3": []}
    for day, g in d.groupby(d.index.date):
        day = pd.Timestamp(day)
        if day.weekday() >= 5:
            continue
        hm = g.index.hour * 60 + g.index.minute
        box = g[(hm >= 540) & (hm < 570)]
        s = g[(hm >= 570) & (hm < 960)]
        if len(box) >= 25 and len(s) >= 300 and box.high.max() > box.low.min():
            hi, lo = box.high.max(), box.low.min()
            cc = c5(s)
            first = None
            for te, c in cc.items():
                if te.hour * 60 + te.minute > 630:
                    break
                side = 1 if c > hi else (-1 if c < lo else 0)
                if side:
                    first = (te, side, c); break
            if first:
                te, side, c = first
                u = up(te)
                if u is not None and u == (side == 1):
                    res = trade(s, te, side, c, lo if side == 1 else hi, COST[m])
                    if res:
                        rows["BASE"].append((day, res[0]))
                        stopped_at = res[1] if res[2] else None
                        if stopped_at is not None and stopped_at.hour * 60 + stopped_at.minute < 690:
                            for t2, c2 in cc[cc.index > stopped_at].items():
                                if t2.hour * 60 + t2.minute > 720:
                                    break
                                if (c2 < lo) if side == 1 else (c2 > hi):
                                    r3 = trade(s, t2, -side, c2, hi if side == 1 else lo, COST[m])
                                    if r3: rows["H3"].append((day, r3[0]))
                                    break
                elif u is not None:  # counter-trend first break -> H1
                    for t2, c2 in cc[cc.index > te].items():
                        if t2.hour * 60 + t2.minute > 660:
                            break
                        s2 = 1 if c2 > hi else (-1 if c2 < lo else 0)
                        if s2 == -side:
                            r1 = trade(s, t2, s2, c2, lo if s2 == 1 else hi, COST[m])
                            if r1: rows["H1"].append((day, r1[0]))
                            break
        b2 = g[(hm >= 780) & (hm < 810)]
        s2 = g[(hm >= 810) & (hm < 960)]
        if len(b2) >= 25 and len(s2) >= 120 and b2.high.max() > b2.low.min():
            hi, lo = b2.high.max(), b2.low.min()
            for te, c in c5(s2).items():
                if te.hour * 60 + te.minute > 870:
                    break
                side = 1 if c > hi else (-1 if c < lo else 0)
                if side:
                    u = up(te)
                    if u is not None and u == (side == 1):
                        r2 = trade(s2, te, side, c, lo if side == 1 else hi, COST[m])
                        if r2: rows["H2"].append((day, r2[0]))
                    break
    return {k: pd.DataFrame(v, columns=["day", "r"]) for k, v in rows.items()}


def desc(t, minyrs=5):
    r = t.r.to_numpy()
    p = (rng.choice(r, (5000, len(r))).mean(1) <= 0).mean()
    yrs = t.groupby(t.day.dt.year).r.mean()
    span = 7.0
    dev, test = t[t.day < "2023"].r.mean(), t[t.day >= "2023"].r.mean()
    ok = r.mean() >= 0.10 and p <= 0.0167 and (yrs > 0).sum() >= minyrs
    return ok, (f"n {len(r)} ({len(r)/span:.0f}/yr) wins {(r > 0).mean():.1%} meanR {r.mean():+.3f} P {p:.4f} "
                f"years+ {(yrs > 0).sum()}/{len(yrs)} DEV {dev:+.3f} TEST {test:+.3f}\n      " +
                " ".join(f"{y}:{v:+.2f}" for y, v in yrs.items()))


def main():
    L = []
    res = {m: run(m) for m in ["NQ", "ES"]}
    base = res["NQ"]["BASE"].set_index("day").r
    L.append("NQ BASE " + desc(res["NQ"]["BASE"])[1])
    for h in ["H1", "H2", "H3"]:
        ok, txt = desc(res["NQ"][h])
        es = res["ES"][h].r.mean()
        ok = ok and es > 0
        x = res["NQ"][h].set_index("day").r
        j = pd.concat([base, x], axis=1, sort=True).fillna(0)
        comb = j.sum(1)
        eq = comb.cumsum(); dd = (eq.cummax() - eq).max()
        L.append(f"{h} NQ {txt}\n   ES mean R {es:+.3f} (n {len(res['ES'][h])}); corr w/ base {j.corr().iloc[0,1]:+.2f}; "
                 f"base+{h} R/yr {comb.sum()/7:+.1f} maxDD {dd:.1f}R -> {'PASS' if ok else 'NOT SHOWN'}")
        res["NQ"][h].to_csv(f"SECOND_EDGE_NQ_{h}_TRADES.csv", index=False)
    open("SECOND_EDGE_OUTPUT.txt", "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
