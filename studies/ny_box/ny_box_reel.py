"""NY 9:00-9:30 box breakout from the StrategyLab reel. Rules: PREREG_NY_BOX_REEL.md (hashed before this ran)."""
import sys
import numpy as np
import pandas as pd

import os
DATA = os.path.join(os.environ.get("BREAKOUT_DATA", os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw")), "futures_{}.F_1m.parquet")
COSTS = {"NQ": 1.0, "ES": 0.75, "GC": 0.32, "SI": 0.008}
rng = np.random.default_rng(20261208)


def load(m):
    d = pd.read_parquet(DATA.format(m), columns=["ts", "open", "high", "low", "close"])
    d = d.set_index("ts").sort_index()
    d.index = d.index.tz_convert("America/New_York")
    return d


def sma_trend(d):
    b = d["close"].resample("15min", label="left", closed="left").last().dropna()
    f, s = b.rolling(50).mean(), b.rolling(200).mean()
    t = pd.DataFrame({"f": f, "s": s}).dropna()
    t.index = t.index + pd.Timedelta(minutes=15)  # time the bar is COMPLETE
    return t


def trades(d, trend, cost, k=3.0, use_filter=True):
    out = []
    for day, g in d.groupby(d.index.date):
        if pd.Timestamp(day).weekday() >= 5:
            continue
        hm = g.index.hour * 60 + g.index.minute
        box = g[(hm >= 540) & (hm < 570)]
        if len(box) < 25:
            continue
        hi, lo = box["high"].max(), box["low"].min()
        if hi <= lo:
            continue
        sess = g[(hm >= 570) & (hm < 960)]
        if len(sess) < 300:
            continue
        c5 = sess["close"].resample("5min", label="left", closed="left").last().dropna()
        entry = None
        for t0, c in c5.items():
            tend = t0 + pd.Timedelta(minutes=5)
            if tend.hour * 60 + tend.minute > 630:
                break
            side = 1 if c > hi else (-1 if c < lo else 0)
            if side == 0:
                continue
            if use_filter:
                ti = trend.index.searchsorted(tend, side="right") - 1
                if ti < 0:
                    break
                row = trend.iloc[ti]
                if (row.f > row.s) != (side == 1):
                    break  # first close outside the box is the signal; against trend -> no trade
            entry = (tend, side, c)
            break
        if entry is None:
            continue
        tend, side, px = entry
        stop = lo if side == 1 else hi
        risk = abs(px - stop)
        if risk <= 0:
            continue
        tgt = px + side * k * risk
        after = sess[sess.index >= tend]
        pnl = None
        for _, b in after.iterrows():
            hit_s = b.low <= stop if side == 1 else b.high >= stop
            hit_t = b.high >= tgt if side == 1 else b.low <= tgt
            if hit_s:
                pnl = -risk
                break
            if hit_t:
                pnl = k * risk
                break
        if pnl is None:
            pnl = side * (after["close"].iloc[-1] - px)
        out.append((pd.Timestamp(day), side, risk, (pnl - cost) / risk, pnl / risk))
    return pd.DataFrame(out, columns=["day", "side", "risk", "r", "r_gross"])


def summary(t, label):
    r = t["r"].to_numpy()
    if len(r) == 0:
        return f"{label}: no trades"
    boots = rng.choice(r, (5000, len(r))).mean(1)
    p = (boots <= 0).mean()
    wins = (t["r_gross"] > 0).mean()
    eq = np.cumsum(r)
    dd = (np.maximum.accumulate(eq) - eq).max()
    pos, neg = r[r > 0].sum(), -r[r < 0].sum()
    yrs = t.groupby(t["day"].dt.year)["r"].mean()
    ypos = (yrs > 0).sum()
    ys = " ".join(f"{y}:{v:+.2f}" for y, v in yrs.items())
    return (f"{label}: n {len(r)}, wins {wins:.1%}, mean R {r.mean():+.3f} (gross {t['r_gross'].mean():+.3f}), "
            f"PF {pos / neg:.2f}, maxDD {dd:.1f}R, boot P {p:.3f}, years+ {ypos}/{len(yrs)}, med risk {t['risk'].median():.2f}\n    {ys}")


def main():
    lines = []
    for m in ["NQ", "ES", "GC", "SI"]:
        d = load(m)
        tr = sma_trend(d)
        c = COSTS[m]
        prim = trades(d, tr, c)
        lines.append(summary(prim, f"{m} filtered 3R cost {c}"))
        if m == "NQ":
            lines.append(summary(trades(d, tr, c, use_filter=False), "NQ unfiltered 3R"))
            lines.append(summary(trades(d, tr, 2.0), "NQ filtered 3R cost 2.0"))
            for k in (2.5, 3.5, 4.0):
                lines.append(summary(trades(d, tr, c, k=k), f"NQ filtered {k}R"))
            r = prim["r"]
            verdict = (r.mean() >= 0.10 and (rng.choice(r.to_numpy(), (5000, len(r))).mean(1) <= 0).mean() <= 0.05
                       and (prim.groupby(prim["day"].dt.year)["r"].mean() > 0).sum() >= 5)
            lines.append(f"PRIMARY VERDICT: {'SHOWN' if verdict else 'NOT SHOWN'}")
            prim.to_csv("NY_BOX_REEL_NQ_TRADES.csv", index=False)
        print("\n".join(lines[-1:]), flush=True)
    open("NY_BOX_REEL_OUTPUT.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
