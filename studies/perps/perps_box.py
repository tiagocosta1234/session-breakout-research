"""Frozen NY-box rule on Binance BTC/ETH perps. Rules: PREREG_PERPS_BOX.md (hashed 2026-12-08 22:09 UTC before any run).
Entry/exit logic = box_newmarkets.trades, copied line for line so the entry price can be returned for the % cost."""
import glob, io, os, sys, zipfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ny_box"))
from ny_box_reel import sma_trend
import box_newmarkets as bn

RAW = os.environ.get("BREAKOUT_DATA", os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw"))
COST = 0.0015
SESS = {"NY": ("America/New_York", 540, 570, 630, 960), "LDN": ("Europe/London", 450, 480, 540, 990),
        "TKY": ("Asia/Tokyo", 510, 540, 600, 900)}
rng = np.random.default_rng(20261208)


def load(sym):
    cache = os.path.join(RAW, f"{sym}.parquet")
    if os.path.exists(cache):
        return pd.read_parquet(cache)
    parts = []
    for f in sorted(glob.glob(os.path.join(RAW, f"{sym}-1m-*.zip"))):
        with zipfile.ZipFile(f) as z:
            raw = z.read(z.namelist()[0]).decode()
        x = pd.read_csv(io.StringIO(raw), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False)
        x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
        parts.append(x)
    x = pd.concat(parts)
    t = x[0].to_numpy()
    t = np.where(t > 1e14, t / 1000, t)  # microseconds -> ms if present
    d = pd.DataFrame({"open": x[1].values, "high": x[2].values, "low": x[3].values, "close": x[4].values},
                     index=pd.to_datetime(t, unit="ms", utc=True))
    d = d[~d.index.duplicated()].sort_index()
    d.index.name = "ts"
    d.to_parquet(cache)
    return d


def trades(d, trend, sess, k=3.0):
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
        cost = COST * px
        out.append((pd.Timestamp(day), side, risk, (pnl - cost) / risk, pnl / risk, risk / px))
    return pd.DataFrame(out, columns=["day", "side", "risk", "r", "r_gross", "risk_pct"])


def main():
    nq = pd.read_csv(os.path.join(HERE, "..", "ny_box", "NY_BOX_REEL_NQ_TRADES.csv"), parse_dates=["day"]).set_index("day").r
    L = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        d = load(sym)
        L.append(f"{sym}: {len(d):,} 1m bars {d.index.min()} .. {d.index.max()}")
        tr = sma_trend(d)
        for sess in ("NY", "LDN", "TKY"):
            t = trades(d, tr, sess)
            ok, line = bn.summ(t, f"{sym[:3]} {sess}", 5)
            a = t[t.day < "2023-01-01"].r.mean(); b = t[t.day >= "2023-01-01"].r.mean()
            ok = ok and a > 0 and b > 0
            j = pd.concat([t.set_index("day").r, nq], axis=1, join="inner")
            line = line.replace("PASS", "PASS?").replace("-> PASS?", "-> " + ("PASS" if ok else "NOT SHOWN (split)"))
            L.append(line + f"\n    2020-22 {a:+.3f} | 2023-26 {b:+.3f} | median stop {t.risk_pct.median():.2%} of price"
                     f" -> cost {COST / t.risk_pct.median():.2f}R | corr w/ NQ NY {j.iloc[:, 0].corr(j.iloc[:, 1]):+.2f}")
            print(L[-1], flush=True)
    open(os.path.join(HERE, "PERPS_BOX_OUTPUT.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
