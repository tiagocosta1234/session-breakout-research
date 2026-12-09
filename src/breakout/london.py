"""Phase 2 (docs/PLAN_LONDON.md): every London breakout signal on a minute grid, Europe/London time.

Grid: one row per session day, one column per minute 00:00-16:29 (990). A 5-minute bar b covers minutes
5b..5b+4 and is complete at minute 5b+5; a c5 entry is at that bar's close and is simulated from minute 5b+5.
"""
import numpy as np
import pandas as pd

TZ = "Europe/London"
NM = 990          # minutes 00:00-16:29
OPEN, W11, W12 = 480, 660, 720
KS = (0.5, 1.0, 2.0, 3.0)


def grid(d_utc):
    d = d_utc.tz_convert(TZ)
    m = d.index.hour * 60 + d.index.minute
    d = d[m < NM]
    m = m[m < NM]
    day = pd.Index(d.index.date)
    days = pd.Index(sorted(set(day)))
    days = days[[pd.Timestamp(x).weekday() < 5 for x in days]]
    pos = days.get_indexer(day)
    ok = pos >= 0
    G = {k: np.full((len(days), NM), np.nan) for k in ("o", "h", "l", "c")}
    for k, col in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close")):
        G[k][pos[ok], np.asarray(m)[ok]] = d[col].to_numpy()[ok]
    valid = np.isfinite(G["c"][:, OPEN:]).sum(1) >= 0.75 * (NM - OPEN)
    keep = np.nonzero(valid)[0]
    G = {k: v[keep] for k, v in G.items()}
    return pd.to_datetime(days[keep]), G


def bars(G, n):
    """n-minute bars: (open, high, low, close) arrays of shape (days, NM // n)."""
    o, h, l, c = (G[k].reshape(len(G[k]), -1, n) for k in "ohlc")
    with np.errstate(all="ignore"):
        hh, ll = np.nanmax(h, 2), np.nanmin(l, 2)
    # last finite close / first finite open in each bar
    def last(a):
        idx = np.where(np.isfinite(a), np.arange(n), -1).max(2)
        out = np.take_along_axis(a, np.clip(idx, 0, None)[..., None], 2)[..., 0]
        return np.where(idx >= 0, out, np.nan)

    def first(a):
        idx = np.where(np.isfinite(a), np.arange(n), n).min(2)
        out = np.take_along_axis(a, np.clip(idx, None, n - 1)[..., None], 2)[..., 0]
        return np.where(idx < n, out, np.nan)
    return first(o), hh, ll, last(c)


def box(G, i, a, b, need=0.8):
    h, l = G["h"][i, a:b], G["l"][i, a:b]
    if np.isfinite(h).sum() < need * (b - a):
        return None
    hi, lo = np.nanmax(h), np.nanmin(l)
    return (hi, lo) if hi > lo else None


def strong(B5, i, b, side):
    o, h, l, c = (x[i, b] for x in B5)
    rng = h - l
    return bool(np.isfinite(rng) and rng > 0 and side * (c - o) >= 0.6 * rng)


def c5_break(B5, i, hi, lo, t_from, t_to):
    """First 5-minute close outside [lo, hi] for bars complete in (t_from, t_to]."""
    c = B5[3][i]
    for b in range(max(t_from // 5, 0), t_to // 5):
        if 5 * b + 5 <= t_from:
            continue
        x = c[b]
        if x > hi:
            return b, 1, x
        if x < lo:
            return b, -1, x
    return None


def stp_break(G, i, hi, lo, m_from, m_to):
    """First 1-minute bar in [m_from, m_to) touching hi or lo; a bar touching both is skipped (no trade)."""
    h, l, o = G["h"][i], G["l"][i], G["o"][i]
    for m in range(m_from, m_to):
        up, dn = h[m] >= hi, l[m] <= lo
        if up and dn:
            return None
        if up:
            return m, 1, max(hi, o[m]) if np.isfinite(o[m]) else hi
        if dn:
            return m, -1, min(lo, o[m]) if np.isfinite(o[m]) else lo
    return None


def sim(G, i, start, side, px, stop, fill_bar, cost):
    """R net / gross / net at 2x cost for targets KS and eod. fill_bar: entry happened inside minute `start`
    (stop / limit fill); a stop touch in that same minute is a loss and the walk starts at the next minute."""
    risk = abs(px - stop)
    if not np.isfinite(risk) or risk <= 0:
        return None
    H, L, C = G["h"][i], G["l"][i], G["c"][i]
    out = {}
    if fill_bar:
        if (side == 1 and L[start] <= stop) or (side == -1 and H[start] >= stop):
            pn = {k: -risk for k in KS + ("eod",)}
            return {k: ((p - cost) / risk, p / risk, (p - 2 * cost) / risk) for k, p in pn.items()}
        start += 1
    if start >= NM:
        return None
    h, lw = H[start:], L[start:]
    fav = (h - px) if side == 1 else (px - lw)
    adv = (px - lw) if side == 1 else (h - px)
    sh = np.nonzero(adv >= risk)[0]
    i_s = sh[0] if len(sh) else 10**9
    cf = C[start:][np.isfinite(C[start:])]
    if len(cf) == 0:
        return None
    eod = side * (cf[-1] - px)
    for k in KS:
        th = np.nonzero(fav >= k * risk)[0]
        i_t = th[0] if len(th) else 10**9
        out[k] = k * risk if i_t < i_s else (-risk if i_s < 10**9 else eod)
    out["eod"] = -risk if i_s < 10**9 else eod
    return {k: ((p - cost) / risk, p / risk, (p - 2 * cost) / risk) for k, p in out.items()}


def signals(days, G):
    """Yield (day index, signal name, start minute, side, px, structural stop, fill_bar, strong or None)."""
    B5, B15 = bars(G, 5), bars(G, 15)
    nd = len(days)
    sess_rng = np.nanmax(G["h"][:, OPEN:], 1) - np.nanmin(G["l"][:, OPEN:], 1)
    widths = {"ORB30": [], "PRE60": [], "ASIA": []}
    for i in range(nd):
        atr = np.nanmean(sess_rng[i - 14:i]) if i >= 14 else None
        boxes = {}
        for n in (5, 15, 30, 60):
            boxes[f"ORB{n}"] = (box(G, i, OPEN, OPEN + n), OPEN + n)
        boxes["PRE60"] = (box(G, i, 420, 480), OPEN)
        boxes["PRE30"] = (box(G, i, 450, 480), OPEN)
        asia = box(G, i, 0, 420, need=0.75)
        boxes["ASIA_w7"] = (asia, 420)
        boxes["ASIA_w8"] = (asia, OPEN)
        if i >= 1:
            pd_ = (np.nanmax(G["h"][i - 1, OPEN:]), np.nanmin(G["l"][i - 1, OPEN:]))
            boxes["PDR"] = (pd_ if pd_[0] > pd_[1] else None, OPEN)
        out = []
        for name, (bx, t0) in boxes.items():
            if bx is None:
                continue
            hi, lo = bx
            t1 = W12 if name == "PDR" else W11
            hit = c5_break(B5, i, hi, lo, t0, t1)
            if hit:
                b, s, px = hit
                stop = (lo if s == 1 else hi) if name != "PDR" else (px - s * 0.5 * atr if atr else None)
                if stop is not None:
                    out.append((f"{name}_c5", 5 * b + 5, s, px, stop, False, strong(B5, i, b, s)))
            hit = stp_break(G, i, hi, lo, t0, t1)
            if hit:
                m, s, px = hit
                stop = (lo if s == 1 else hi) if name != "PDR" else (px - s * 0.5 * atr if atr else None)
                if stop is not None:
                    out.append((f"{name}_stp", m, s, px, stop, True, None))
        # DON
        c5, h5, l5 = B5[3][i], B5[1][i], B5[2][i]
        for N in (6, 12, 24):
            for b in range(OPEN // 5, W11 // 5):
                if b - N < 0:
                    continue
                with np.errstate(all="ignore"):
                    hh, ll = np.nanmax(h5[b - N:b]), np.nanmin(l5[b - N:b])
                if not np.isfinite(c5[b]) or not np.isfinite(hh):
                    continue
                s = 1 if c5[b] > hh else (-1 if c5[b] < ll else 0)
                if s:
                    out.append((f"DON{N}", 5 * b + 5, s, c5[b], ll if s == 1 else hh, False, None))
                    break
        # VOL
        o0 = G["o"][i, OPEN]
        if atr and np.isfinite(o0):
            for a in (0.10, 0.25, 0.50):
                hit = stp_break(G, i, o0 + a * atr, o0 - a * atr, OPEN, W11)
                if hit:
                    m, s, px = hit
                    out.append((f"VOL{a}", m, s, px, o0, True, None))
        # FADE / RETEST / SQZ on ORB30, PRE60, ASIA (window from 08:00)
        for key, (bx, t0) in (("ORB30", boxes["ORB30"]), ("PRE60", boxes["PRE60"]), ("ASIA", boxes["ASIA_w8"])):
            if bx is None:
                continue
            hi, lo = bx
            hit = c5_break(B5, i, hi, lo, t0, W11)
            w = widths[key]
            if hit and len(w) >= 60 and (hi - lo) < np.percentile(w[-60:], 33):
                b, s, px = hit
                out.append((f"SQZ_{key}", 5 * b + 5, s, px, lo if s == 1 else hi, False, strong(B5, i, b, s)))
            w.append(hi - lo)
            if not hit:
                continue
            b, s, px = hit
            # FADE: close back inside within 30 minutes
            for b2 in range(b + 1, min(b + 7, NM // 5)):
                x = c5[b2]
                if (s == 1 and x < hi) or (s == -1 and x > lo):
                    with np.errstate(all="ignore"):
                        ext = np.nanmax(h5[b:b2 + 1]) if s == 1 else np.nanmin(l5[b:b2 + 1])
                    out.append((f"FADE_{key}", 5 * b2 + 5, -s, x, ext, False, strong(B5, i, b2, -s)))
                    break
            # RETEST: limit at the broken edge within 60 minutes, before 12:00
            edge = hi if s == 1 else lo
            for m in range(5 * b + 5, min(5 * b + 65, W12)):
                lm, hm, om = G["l"][i, m], G["h"][i, m], G["o"][i, m]
                if (s == 1 and lm <= edge) or (s == -1 and hm >= edge):
                    fpx = edge if not np.isfinite(om) else (min(edge, om) if s == 1 else max(edge, om))
                    out.append((f"RET_{key}", m, s, fpx, lo if s == 1 else hi, True, None))
                    break
        # INSIDE: first inside 15-minute bar 08:00-10:45, stop break within the next 60 minutes
        h15, l15 = B15[1][i], B15[2][i]
        for q in range(OPEN // 15, 660 // 15):
            if h15[q] <= h15[q - 1] and l15[q] >= l15[q - 1] and h15[q] > l15[q]:
                hit = stp_break(G, i, h15[q], l15[q], 15 * q + 15, min(15 * q + 75, NM))
                if hit:
                    m, s, px = hit
                    out.append(("INSIDE", m, s, px, l15[q] if s == 1 else h15[q], True, None))
                break
        for sig in out:
            yield (i, atr) + sig
