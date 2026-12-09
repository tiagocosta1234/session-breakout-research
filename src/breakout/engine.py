"""Session slicing and trade simulation. All signals use only bars that closed at or before the entry bar."""
import numpy as np
import pandas as pd


def trend_up(d_utc):
    """15-minute SMA50 > SMA200 (24h bars), stamped at the time each 15-minute bar is complete."""
    b = d_utc["close"].resample("15min", label="left", closed="left").last().dropna()
    f, s = b.rolling(50).mean(), b.rolling(200).mean()
    t = pd.DataFrame({"up": f > s, "ok": s.notna()})
    t.index = t.index + pd.Timedelta(minutes=15)
    return t[t.ok].up


def session_days(d_utc, tz, open_m, flat_m, pre_m=60):
    """Yield one dict per weekday session-day: pre-open bars (pre_m minutes) and session bars, in local time."""
    d = d_utc.tz_convert(tz)
    hm = d.index.hour * 60 + d.index.minute
    keep = (hm >= open_m - pre_m) & (hm < flat_m)
    d = d[keep]
    hm = hm[keep]
    for day, idx in pd.Series(np.arange(len(d)), index=d.index.date).groupby(level=0):
        if pd.Timestamp(day).weekday() >= 5:
            continue
        ii = idx.to_numpy()
        m = hm[ii]
        sess = ii[m >= open_m]
        if len(sess) < 0.75 * (flat_m - open_m):
            continue
        yield dict(day=pd.Timestamp(day), pre=d.iloc[ii[m < open_m]], s=d.iloc[sess], open_m=open_m)


def resample_close(s, minutes, end_minute=None):
    """Closes of `minutes`-bars from 1-minute bars; index = time the bar is complete (local)."""
    if minutes == 1:
        c = s["close"]
        out = pd.Series(c.to_numpy(), index=c.index + pd.Timedelta(minutes=1))
    else:
        c = s["close"].resample(f"{minutes}min", label="left", closed="left").last().dropna()
        out = pd.Series(c.to_numpy(), index=c.index + pd.Timedelta(minutes=minutes))
    return out


def exit_r(s, t_entry, side, px, stop, k, cost):
    """Simulate from the first 1-minute bar that opens at/after t_entry. Returns (R net, R gross)."""
    risk = abs(px - stop)
    if risk <= 0:
        return None
    a = s[s.index >= t_entry]
    if len(a) == 0:
        return None
    tgt = px + side * k * risk
    H, L = a["high"].to_numpy(), a["low"].to_numpy()
    hs = (L <= stop) if side == 1 else (H >= stop)
    ht = (H >= tgt) if side == 1 else (L <= tgt)
    i_s = hs.argmax() if hs.any() else 10**9
    i_t = ht.argmax() if ht.any() else 10**9
    if i_s == i_t == 10**9:
        pnl = side * (a["close"].iloc[-1] - px)
    else:
        pnl = -risk if i_s <= i_t else k * risk
    return (pnl - cost) / risk, pnl / risk
