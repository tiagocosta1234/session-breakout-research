"""The 16 breakout variants of docs/PLAN.md. Each returns a list of (day, R net, R gross, R net at 2x cost)."""
import numpy as np
import pandas as pd

from .engine import exit_r, resample_close, session_days

VARIANTS = (
    [("B1", dict(k=k, trend=tf)) for k in (2.0, 3.0) for tf in (True, False)]
    + [("B2", dict(k=k, n=n)) for k in (2.0, 3.0) for n in (15, 30)]
    + [("B3", dict(k=k)) for k in (2.0, 3.0)]
    + [("B4", dict(k=k, a=a)) for k in (2.0, 3.0) for a in (0.25, 0.5)]
    + [("B5", dict(k=k)) for k in (2.0, 3.0)]
)


def vname(fam, p):
    return fam + "_" + "_".join(f"{a}{v}" for a, v in p.items())


def first_break(closes, hi, lo, t_from, t_to):
    """First close strictly outside [lo, hi] completed in (t_from, t_to]: (time, side, price) or None."""
    c = closes[(closes.index > t_from) & (closes.index <= t_to)]
    out = (c > hi) | (c < lo)
    if not out.any():
        return None
    t = out.idxmax()
    px = c.loc[t]
    return t, (1 if px > hi else -1), px


def run_symbol_session(d_utc, tz, open_m, flat_m, cost, cost_pct, up):
    """All 16 variants on one symbol-session. `up` = trend_up() series (UTC index)."""
    res = {vname(f, p): [] for f, p in VARIANTS}
    upl = up.copy()
    upl.index = upl.index.tz_convert(tz)
    up_t, up_v = upl.index.values, upl.to_numpy()
    prev_range, ranges = None, []
    for sd in session_days(d_utc, tz, open_m, flat_m):
        day, pre, s = sd["day"], sd["pre"], sd["s"]
        t_open = day.tz_localize(tz) + pd.Timedelta(minutes=open_m)
        o = s["open"].iloc[0]
        c_cost = cost * o if cost_pct else cost
        atr = np.mean(ranges[-14:]) if len(ranges) >= 14 else None
        c5 = resample_close(s, 5)
        c1 = resample_close(s, 1)

        def add(name, hit, stop, k):
            if hit is None:
                return
            t, side, px = hit
            r = exit_r(s, t, side, px, stop, k, c_cost)
            if r is None:
                return
            risk = abs(px - stop)
            res[name].append((day, r[0], r[1], r[0] - c_cost / risk))

        def trend_ok(t, side):
            i = np.searchsorted(up_t, t.to_datetime64(), side="right") - 1
            return i >= 0 and bool(up_v[i]) == (side == 1)

        # B1 pre-open box (30 min before the open)
        box = pre[pre.index >= t_open - pd.Timedelta(minutes=30)]
        if len(box) >= 25 and box["high"].max() > box["low"].min():
            hi, lo = box["high"].max(), box["low"].min()
            hit = first_break(c5, hi, lo, t_open, t_open + pd.Timedelta(minutes=60))
            for f, p in VARIANTS:
                if f != "B1" or hit is None:
                    continue
                if p["trend"] and not trend_ok(hit[0], hit[1]):
                    continue
                add(vname(f, p), hit, lo if hit[1] == 1 else hi, p["k"])
        # B2 opening range
        for n in (15, 30):
            orr = s[s.index < t_open + pd.Timedelta(minutes=n)]
            if len(orr) < 0.8 * n:
                continue
            hi, lo = orr["high"].max(), orr["low"].min()
            if hi <= lo:
                continue
            t0 = t_open + pd.Timedelta(minutes=n)
            hit = first_break(c5, hi, lo, t0, t0 + pd.Timedelta(minutes=90))
            for k in (2.0, 3.0):
                if hit is not None:
                    add(vname("B2", dict(k=k, n=n)), hit, lo if hit[1] == 1 else hi, k)
        # B3 prior session range, stop 0.5 x ATR14
        if prev_range is not None and atr:
            hi, lo = prev_range
            hit = first_break(c5, hi, lo, t_open, t_open + pd.Timedelta(minutes=120))
            if hit is not None:
                for k in (2.0, 3.0):
                    add(vname("B3", dict(k=k)), hit, hit[2] - hit[1] * 0.5 * atr, k)
        # B4 volatility breakout around the session open
        if atr:
            for a in (0.25, 0.5):
                hit = first_break(c1, o + a * atr, o - a * atr, t_open, t_open + pd.Timedelta(minutes=120))
                if hit is not None:
                    for k in (2.0, 3.0):
                        add(vname("B4", dict(k=k, a=a)), hit, o, k)
        # B5 intraday Donchian: 12 five-minute bars (pre-open included)
        allb = pd.concat([pre, s])
        h5 = allb["high"].resample("5min", label="left", closed="left").max().dropna()
        l5 = allb["low"].resample("5min", label="left", closed="left").min().dropna()
        cc = allb["close"].resample("5min", label="left", closed="left").last().dropna()
        hh = h5.rolling(12).max().shift(1)
        ll = l5.rolling(12).min().shift(1)
        for t0 in cc.index:
            tend = t0 + pd.Timedelta(minutes=5)
            if tend <= t_open or np.isnan(hh.get(t0, np.nan)):
                continue
            if tend > t_open + pd.Timedelta(minutes=120):
                break
            c = cc[t0]
            side = 1 if c > hh[t0] else (-1 if c < ll[t0] else 0)
            if side:
                stop = ll[t0] if side == 1 else hh[t0]
                for k in (2.0, 3.0):
                    add(vname("B5", dict(k=k)), (tend, side, c), stop, k)
                break
        prev_range = (s["high"].max(), s["low"].min())
        ranges.append(prev_range[0] - prev_range[1])
    return {k: pd.DataFrame(v, columns=["day", "r", "r_gross", "r_2x"]) for k, v in res.items()}
