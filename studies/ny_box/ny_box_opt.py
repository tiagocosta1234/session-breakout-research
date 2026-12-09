"""Optimise the NY box breakout. Rules and selection: PREREG_NY_BOX_OPT.md (hashed before this ran).
Vectorised engine: days x minutes (08:30..15:59 NY) matrices."""
import itertools, sys
import numpy as np, pandas as pd

import os
DATA = os.path.join(os.environ.get("BREAKOUT_DATA", os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw")), "futures_{}.F_1m.parquet")
T0 = 8 * 60 + 30            # grid starts 08:30
NM = 16 * 60 - T0           # 450 minutes, last bar 15:59
rng = np.random.default_rng(20261208)
DEV_END = pd.Timestamp("2022-12-31")


def build(m):
    d = pd.read_parquet(DATA.format(m), columns=["ts", "open", "high", "low", "close"]).set_index("ts").sort_index()
    d.index = d.index.tz_convert("America/New_York")
    # 15m SMA50/200 state, keyed by bar completion time
    b = d["close"].resample("15min", label="left", closed="left").last().dropna()
    st = (b.rolling(50).mean() > b.rolling(200).mean()).astype(float).where(b.rolling(200).mean().notna())
    st.index = st.index + pd.Timedelta(minutes=15)
    d = d[d.index.dayofweek < 5]
    mins = d.index.hour * 60 + d.index.minute - T0
    d = d[(mins >= 0) & (mins < NM)]
    mins = mins[(mins >= 0) & (mins < NM)]
    day = d.index.normalize().tz_localize(None)
    days = pd.Index(sorted(set(day)))
    di = days.get_indexer(day)
    shp = (len(days), NM)
    O, H, L, C = (np.full(shp, np.nan) for _ in range(4))
    for A, col in ((O, "open"), (H, "high"), (L, "low"), (C, "close")):
        A[di, mins] = d[col].to_numpy()
    ok = (np.isfinite(C[:, 60:]).sum(1) >= 360) & (np.isfinite(C[:, :60]).sum(1) >= 50)
    O, H, L, C, days = O[ok], H[ok], L[ok], C[ok], days[ok]
    Cf = pd.DataFrame(C).ffill(axis=1).to_numpy()
    # 15m trend state at each minute END (entry at close of minute j happens at T0+j+1)
    grid_end = (pd.DatetimeIndex(np.repeat(days.values, NM)).tz_localize("America/New_York")
                + pd.to_timedelta(np.tile(np.arange(NM) + T0 + 1, len(days)), unit="m"))
    s15 = st.reindex(st.index.union(grid_end)).ffill().reindex(grid_end).to_numpy().reshape(len(days), NM)
    # daily trend: prior close vs SMA20 of closes; prior day close vs its 09:30 open
    close = Cf[:, -1]
    sma20 = pd.Series(close).rolling(20).mean().to_numpy()
    dtrend = np.r_[np.nan, (close > sma20)[:-1].astype(float)]
    dtrend[np.r_[True, np.isnan(sma20)[:-1]]] = np.nan
    o930 = O[:, 60]
    pdir = np.r_[np.nan, (close > o930)[:-1].astype(float)]
    return dict(O=O, H=H, L=L, C=Cf, days=days, s15=s15, dtrend=dtrend, pdir=pdir)


BOXES = {"0900-0930": (30, 60), "0830-0930": (0, 60), "0930-0945": (60, 75)}
CUTS = {"1000": 90, "1030": 120, "1100": 150}   # minute index (end time) limit
TGTS = [1.0, 1.5, 2.0, 3.0, 4.0, np.inf]


def first_idx(mask):
    any_ = mask.any(1)
    return np.where(any_, mask.argmax(1), NM + 1)


def run(X, cost):
    H, L, C = X["H"], X["L"], X["C"]
    Hn, Ln = np.nan_to_num(H, nan=-np.inf), np.nan_to_num(L, nan=np.inf)
    D = len(C)
    ar = np.arange(NM)
    rows, store = [], {}
    widths = {}
    for bname, (a, b) in BOXES.items():
        hi = np.nanmax(H[:, a:b], 1); lo = np.nanmin(L[:, a:b], 1)
        w = hi - lo
        med = pd.Series(w).rolling(20).median().shift(1).to_numpy()
        widths[bname] = (hi, lo, w, med)
    for bname, etf, cname, stp in itertools.product(BOXES, ("5m", "1m"), CUTS, ("side", "mid")):
        a, b = BOXES[bname]
        hi, lo, w, med = widths[bname]
        step = 5 if etf == "5m" else 1
        cand = np.arange(b + step - 1, CUTS[cname], step)        # candle last-minute indices
        cc = C[:, cand]
        sg = np.where(cc > hi[:, None], 1, np.where(cc < lo[:, None], -1, 0))
        has = (sg != 0).any(1)
        k = (sg != 0).argmax(1)
        side = np.where(has, sg[np.arange(D), k], 0)
        m = np.where(has, cand[k], -1)
        px = np.where(has, cc[np.arange(D), k], np.nan)
        stop = np.where(side == 1, lo, hi) if stp == "side" else (hi + lo) / 2
        risk = np.abs(px - stop)
        valid = has & (risk >= 0.25) & np.isfinite(w) & (w > 0)
        after = ar[None, :] > m[:, None]
        sL, sS = side == 1, side == -1
        stop_hit = np.where(sL[:, None], Ln <= stop[:, None], Hn >= stop[:, None]) & after
        i_stop = first_idx(stop_hit)
        oneR = px + side * risk
        i_1r = first_idx(np.where(sL[:, None], Hn >= oneR[:, None], Ln <= oneR[:, None]) & after)
        be_hit = np.where(sL[:, None], Ln <= px[:, None], Hn >= px[:, None]) & (ar[None, :] > i_1r[:, None])
        i_be = first_idx(be_hit)
        # direction-filter states at entry minute
        mm = np.clip(m, 0, NM - 1)
        f15 = X["s15"][np.arange(D), mm]
        filt = {"none": np.ones(D, bool),
                "sma15m": np.isfinite(f15) & ((f15 == 1) == sL),
                "daily20": np.isfinite(X["dtrend"]) & ((X["dtrend"] == 1) == sL),
                "prevday": np.isfinite(X["pdir"]) & ((X["pdir"] == 1) == sL)}
        wf = {"all": np.ones(D, bool), "narrow": np.isfinite(med) & (w < med), "wide": np.isfinite(med) & (w >= med)}
        for tg, be in itertools.product(TGTS, (False, True)):
            if np.isfinite(tg):
                tgt = px + side * tg * risk
                i_t = first_idx(np.where(sL[:, None], Hn >= tgt[:, None], Ln <= tgt[:, None]) & after)
            else:
                i_t = np.full(D, NM + 1)
            i_s = np.minimum(i_stop, i_be) if (be and tg > 1) else i_stop
            loss_px = np.where((i_be < i_stop) & be & (tg > 1), px, stop)
            pts = np.where(i_s <= i_t, np.where(i_s <= NM, side * (loss_px - px), np.nan), np.nan)
            pts = np.where(np.isnan(pts) & (i_t <= NM), side * (tgt - px) if np.isfinite(tg) else 0, pts)
            pts = np.where(np.isnan(pts), side * (C[:, -1] - px), pts)
            R = (pts - cost) / risk
            for fn, wn in itertools.product(filt, wf):
                sel = valid & filt[fn] & wf[wn]
                key = (bname, etf, cname, stp, tg, be, fn, wn)
                store[key] = (sel, R, pts)
    return store


def stats(sel, R, pts, days, lo=None, hi=None):
    s = sel.copy()
    if lo is not None: s &= days >= lo
    if hi is not None: s &= days <= hi
    r = R[s]
    if len(r) == 0: return 0, np.nan, np.nan
    return len(r), r.mean(), (pts[s] > 0).mean()


def boot_p(r):
    return (rng.choice(r, (5000, len(r))).mean(1) <= 0).mean()


def main():
    X = build("NQ")
    store = run(X, 1.0)
    days = X["days"]
    rows = []
    for key, (sel, R, pts) in store.items():
        n, mr, wr = stats(sel, R, pts, days, hi=DEV_END)
        rows.append(key + (n, mr, wr))
    cols = ["box", "entry", "cutoff", "stop", "target", "be", "filter", "width", "n_dev", "R_dev", "win_dev"]
    df = pd.DataFrame(rows, columns=cols)
    elig = df[df.n_dev >= 120].sort_values("R_dev", ascending=False)
    base = ("0900-0930", "5m", "1030", "side", 3.0, False, "sma15m", "all")
    out = [f"configs {len(df)}, eligible (n_dev>=120) {len(elig)}"]
    bidx = elig.index[(elig[cols[:8]].apply(tuple, axis=1) == base)]
    out.append(f"baseline DEV rank {list(elig.index).index(bidx[0]) + 1 if len(bidx) else 'n/a'} of {len(elig)}")
    out.append("TOP 10 by DEV mean R:\n" + elig.head(10).to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    p1 = tuple(elig.iloc[0][cols[:8]])
    e2 = elig[elig.win_dev >= 0.50]
    p2 = tuple(e2.iloc[0][cols[:8]]) if len(e2) else None
    out.append("TOP 5 with DEV win rate >= 50%:\n" + e2.head(5).to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    # TEST single look
    test_lo = pd.Timestamp("2023-01-01")
    sel, R, pts = store[base]
    bn, bm, bw = stats(sel, R, pts, days, lo=test_lo)
    out.append(f"\nBASELINE TEST: n {bn}, mean R {bm:+.3f}, wins {bw:.1%}")
    picks = {"P1": p1, "P2": p2}
    for name, key in picks.items():
        if key is None:
            out.append(f"{name}: none eligible"); continue
        sel, R, pts = store[key]
        n, mr, wr = stats(sel, R, pts, days, lo=test_lo)
        rt = R[sel & (days >= test_lo)]
        p = boot_p(rt) if len(rt) else 1
        yrs = pd.Series(R[sel], index=days[sel]).groupby(days[sel].year).mean()
        verdict = "REPLACES BASELINE" if (mr >= bm and p <= 0.05) else "baseline stays"
        out.append(f"{name} {key}\n   TEST n {n}, mean R {mr:+.3f}, wins {wr:.1%}, boot P {p:.3f} -> {verdict}\n   by year: "
                   + " ".join(f"{y}:{v:+.2f}" for y, v in yrs.items()))
    # ES replication (descriptive)
    XE = build("ES"); se = run(XE, 0.75)
    for name, key in list(picks.items()) + [("BASE", base)]:
        if key is None: continue
        sel, R, pts = se[key]
        n, mr, wr = stats(sel, R, pts, XE["days"])
        out.append(f"ES {name}: n {n}, mean R {mr:+.3f}, wins {wr:.1%}")
    txt = "\n".join(out); print(txt); open("NY_BOX_OPT_OUTPUT.txt", "w").write(txt + "\n")
    df.to_csv("NY_BOX_OPT_DEV_GRID.csv", index=False)


if __name__ == "__main__":
    main()
