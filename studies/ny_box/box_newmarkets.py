"""Frozen NY-box rule on new markets/sessions. Rules: PREREG_BOX_NEWMARKETS.md (hashed before this ran)."""
import numpy as np
import pandas as pd
from ny_box_reel import load, sma_trend

rng = np.random.default_rng(20261208)
COSTS = {"NQ": 1.0, "ES": 0.75, "GC": 0.32, "SI": 0.008, "DOW": 4.4}
SESS = {"NY": ("America/New_York", 540, 570, 630, 960), "LDN": ("Europe/London", 450, 480, 540, 990)}


def load_dow():
    d = pd.read_parquet(__import__("os").environ.get("BREAKOUT_DOW", "DOW_M1_rates.parquet"))  # broker CFD bars, not included
    ts = pd.to_datetime(d["t"], unit="s") - pd.Timedelta(hours=7)  # broker server = New York + 7 h
    ts = ts.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT")
    out = pd.DataFrame({"open": (d.bo + d.ao) / 2, "high": (d.bh + d.ah) / 2, "low": (d.bl + d.al) / 2,
                        "close": (d.bc + d.ac) / 2}).set_index(ts)
    return out[out.index.notna()].sort_index()


def trades(d, trend, cost, sess, k=3.0):
    tz, b0, op, cut, cl = SESS[sess]
    d = d.tz_convert(tz)
    tr = trend.copy(); tr.index = tr.index.tz_convert(tz)
    tri, trup = tr.index.values, (tr.f > tr.s).to_numpy()
    out = []
    for day, g in d.groupby(d.index.date):
        if pd.Timestamp(day).weekday() >= 5:
            continue
        hm = g.index.hour * 60 + g.index.minute
        box = g[(hm >= b0) & (hm < op)]
        if len(box) < 25:
            continue
        hi, lo = box.high.max(), box.low.min()
        if hi <= lo:
            continue
        s = g[(hm >= op) & (hm < cl)]
        if len(s) < 0.75 * (cl - op):
            continue
        c5 = s.close.resample("5min", label="left", closed="left").last().dropna()
        entry = None
        for t0, c in c5.items():
            tend = t0 + pd.Timedelta(minutes=5)
            if tend.hour * 60 + tend.minute > cut:
                break
            side = 1 if c > hi else (-1 if c < lo else 0)
            if side == 0:
                continue
            ti = np.searchsorted(tri, tend.to_datetime64(), side="right") - 1
            if ti >= 0 and trup[ti] == (side == 1):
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
        a = s[s.index >= tend]
        H, L = a.high.to_numpy(), a.low.to_numpy()
        hs = (L <= stop) if side == 1 else (H >= stop)
        ht = (H >= tgt) if side == 1 else (L <= tgt)
        i_s = hs.argmax() if hs.any() else 10**9
        i_t = ht.argmax() if ht.any() else 10**9
        if i_s == i_t == 10**9:
            pnl = side * (a.close.iloc[-1] - px)
        else:
            pnl = -risk if i_s <= i_t else k * risk
        out.append((pd.Timestamp(day), side, risk, (pnl - cost) / risk, pnl / risk))
    return pd.DataFrame(out, columns=["day", "side", "risk", "r", "r_gross"])


def summ(t, label, minyrs):
    r = t.r.to_numpy()
    p = (rng.choice(r, (5000, len(r))).mean(1) <= 0).mean()
    yrs = t.groupby(t.day.dt.year).r.mean()
    nyr = len(t) / ((t.day.max() - t.day.min()).days / 365.25)
    ok = r.mean() >= 0.10 and p <= 0.01 and (yrs > 0).sum() >= minyrs
    ys = " ".join(f"{y}:{v:+.2f}" for y, v in yrs.items())
    return ok, (f"{label}: n {len(r)} ({nyr:.0f}/yr), wins {(t.r_gross > 0).mean():.1%}, mean R {r.mean():+.3f} "
                f"(gross {t.r_gross.mean():+.3f}), boot P {p:.4f}, years+ {(yrs > 0).sum()}/{len(yrs)} -> "
                f"{'PASS' if ok else 'NOT SHOWN'}\n    {ys}")


def main():
    nq = pd.read_csv("NY_BOX_REEL_NQ_TRADES.csv", parse_dates=["day"]).set_index("day").r
    lines, streams = [], {}
    jobs = [("H1", "DOW", "NY", 4), ("H2", "NQ", "LDN", 5), ("H3", "ES", "LDN", 5), ("H4", "GC", "LDN", 5),
            ("H5", "SI", "LDN", 5), ("desc", "DOW", "LDN", 99)]
    cache = {}
    for h, m, ses, minyrs in jobs:
        if m not in cache:
            d = load_dow() if m == "DOW" else load(m)
            cache = {m: (d, sma_trend(d))}
        d, tr = cache[m]
        t = trades(d, tr, COSTS[m], ses)
        ok, txt = summ(t, f"{h} {m} {ses}", minyrs)
        s = t.set_index("day").r
        j = pd.concat([nq, s], axis=1, keys=["nq", "x"]).fillna(0)
        both = pd.concat([nq, s], axis=1, join="inner")
        txt += f"\n    corr w/ NQ NY daily R {j.corr().iloc[0, 1]:+.2f}; same-day overlap {len(both)} days"
        lines.append(txt); print(txt, flush=True)
        t.to_csv(f"BOX_NEW_{m}_{ses}_TRADES.csv", index=False)
    open("BOX_NEWMARKETS_OUTPUT.txt", "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
