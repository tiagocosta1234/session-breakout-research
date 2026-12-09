"""Top-3 cards: for every study, the 3 variants with the best mean R over all years (minimum trade count), with
equity curves (cumulative R) and R statistics. Ranking over all years is HINDSIGHT and descriptive only; each card
also prints the study's pre-registered verdict, which is what counts.

Env: BREAKOUT_DATA (CME + Binance 1m files), EMA_STUDY (optional path to an ema-futures-study checkout).
Output: results/top3/<study>.png, results/top3/TOP3.md, results/top3/top3_stats.csv.
"""
import glob
import math
import os
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NYB = os.path.join(ROOT, "studies", "ny_box")
sys.path[:0] = [NYB, os.path.join(ROOT, "studies", "perps")]
OUT = os.path.join(ROOT, "results", "top3")
os.makedirs(OUT, exist_ok=True)
SPLIT = pd.Timestamp("2023-01-01")


def defs(path, marker):
    """Execute a study script only up to `marker` (its function definitions), without running its body."""
    src = open(path).read().split(marker)[0]
    ns = {"__name__": "defs", "__file__": path}
    exec(compile(src, path, "exec"), ns)
    return ns


def ser(df, day="day", r="r"):
    x = df[[day, r]].dropna()
    return pd.Series(x[r].to_numpy(float), index=pd.to_datetime(x[day])).sort_index()


def stats(s, split):
    r = s.to_numpy()
    n = len(r)
    eq = np.cumsum(r)
    dd = float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max())
    sd = r.std(ddof=1)
    t = r.mean() / sd * math.sqrt(n) if sd > 0 else np.nan
    p = 0.5 * math.erfc(t / math.sqrt(2)) if np.isfinite(t) else np.nan
    pos, neg = r[r > 0].sum(), -r[r < 0].sum()
    yrs = max((s.index[-1] - s.index[0]).days / 365.25, 0.5)
    dv, ts = s[s.index < split], s[s.index >= split]
    return dict(trades=n, per_year=n / yrs, win=(r > 0).mean(), mean_r=r.mean(), total_r=eq[-1], max_dd_r=dd,
                pf=pos / neg if neg > 0 else np.inf, p=p, dev_mean=dv.mean() if len(dv) else np.nan,
                test_mean=ts.mean() if len(ts) else np.nan, test_n=len(ts))


_SIG, _DATA = {}, {}


def data(m):
    from ny_box_reel import load, sma_trend
    if m not in _DATA:
        d = load(m)
        _DATA[m] = (d, sma_trend(d))
    return _DATA[m]


def sigs(m):
    from box_limit import signals
    if m not in _SIG:
        _SIG[m] = signals(*data(m))
    return _SIG[m]


COSTS = {"NQ": 1.0, "ES": 0.75, "GC": 0.32, "SI": 0.008}
TICK = {"NQ": 0.25, "ES": 0.25, "GC": 0.1, "SI": 0.005}
REEL = os.path.join(NYB, "trades", "NY_BOX_REEL_NQ_TRADES.csv")


# ---------- one function per study: returns {variant name: Series of R indexed by day} ----------
def phase1():
    return {os.path.basename(f)[:-4].replace("_", " "): ser(pd.read_csv(f))
            for f in glob.glob(os.path.join(ROOT, "results", "trades", "*.csv"))}


def phase2():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "results", "london", "trades_*.csv.gz"))):
        sym = f.split("trades_")[1][:2]
        t = pd.read_csv(f, parse_dates=["day"])
        for (sig, st, k), g in t.groupby(["sig", "stop", "k"]):
            out[f"{sym} {sig} {st} k{k}"] = ser(g)
            out[f"{sym} {sig} {st} k{k} trend"] = ser(g[g.tr])
            if any(x in sig for x in ("_c5", "FADE_", "SQZ_")):
                out[f"{sym} {sig} {st} k{k} strong"] = ser(g[g.sc == True])  # noqa: E712
    return out


def reel():
    from ny_box_reel import trades
    out = {}
    d, tr = data("NQ")
    for k in (2.5, 3.0, 3.5, 4.0):
        for f in (True, False):
            out[f"NQ {k}R {'trend' if f else 'no filter'}"] = ser(trades(d, tr, 1.0, k=k, use_filter=f))
    for m in ("ES", "GC", "SI"):
        out[f"{m} 3.0R trend"] = ser(trades(*data(m), COSTS[m]))
    return out


def opt():
    ns = defs(os.path.join(NYB, "ny_box_opt.py"), "\nif __name__")
    X = ns["build"]("NQ")
    store = ns["run"](X, 1.0)
    days = pd.to_datetime(X["days"])
    return {" ".join(map(str, k)): pd.Series(R[sel], index=days[sel]).sort_index() for k, (sel, R, pts) in store.items()}


def newmarkets():
    return {os.path.basename(f)[8:-11].replace("_", " "): ser(pd.read_csv(f))
            for f in glob.glob(os.path.join(NYB, "trades", "BOX_NEW_*_TRADES.csv"))}


def narrow():
    from box_limit import run
    out = {}
    for m in ("NQ", "ES", "GC", "SI"):
        d, _ = data(m)
        hm = d.index.hour * 60 + d.index.minute
        rth = d[(hm >= 570) & (hm < 960)]
        g = rth.groupby(rth.index.date)
        atr = (g.high.max() - g.low.min()).rolling(14).mean().shift(1)
        atr.index = pd.to_datetime(atr.index)
        res = run(sigs(m), COSTS[m], TICK[m], "MKT")
        res["w"] = [(hi - lo) / atr.get(pd.Timestamp(day), np.nan) for day, side, tend, c, hi, lo, s in sigs(m)]
        res = res.dropna(subset=["w", "r"])
        out[f"{m} all days"] = ser(res)
        out[f"{m} narrow box"] = ser(res[res.w < 0.1122])
    return out


def limit():
    from box_limit import run
    return {f"{m} {mode}": ser(run(sigs(m), COSTS[m], TICK[m], mode)) for m in ("NQ", "ES", "GC", "SI")
            for mode in ("MKT", "L1", "L2", "L1touch", "L1to16")}


def management():
    ns = defs(os.path.join(NYB, "management.py"), "\nL = []")
    out = {}
    for m in ("NQ", "ES"):
        t = ns["trades"](m, COSTS[m])
        for mode in ("BASE", "M1", "M2", "M3"):
            out[f"{m} {mode}"] = ser(t, r=mode)
    return out


def second_edge():
    out = {"NQ base (NY box)": ser(pd.read_csv(REEL))}
    for f in glob.glob(os.path.join(NYB, "trades", "SECOND_EDGE_NQ_H*_TRADES.csv")):
        out["NQ " + f.split("_NQ_")[1][:2]] = ser(pd.read_csv(f))
    return out


def _features():
    F = pd.read_csv(os.path.join(NYB, "WIN_DAYS_FEATURES.csv"), parse_dates=["day"])
    F = F[["day"] + [f"F{i}" for i in range(1, 11)]]
    dev = F[F.day < SPLIT]
    for f in [f"F{i}" for i in range(1, 11)]:
        if f in ("F7", "F8"):
            F[f + "b"] = F[f].astype(int)
        else:
            F[f + "b"] = np.digitize(F[f], np.quantile(dev[f], [1 / 3, 2 / 3]))
    return F


def seventy():
    import itertools
    ns = defs(os.path.join(NYB, "management.py"), "\ndef trades")
    rows = []
    for day, side, tend, c, hi, lo, s in sigs("NQ"):
        stop = lo if side == 1 else hi
        risk = abs(c - stop)
        if risk > 0:
            rows.append((day, (ns["sim"](s[s.index >= tend], side, c, risk, "BASE", k=2.0) - 1.0) / risk - 0.05))
    F = _features().merge(pd.DataFrame(rows, columns=["day", "r"]).assign(day=lambda x: pd.to_datetime(x.day)), on="day")
    conds = [(f, v) for f in [f"F{i}" for i in range(1, 11)] for v in sorted(F[f + "b"].unique())]
    cells = [(c,) for c in conds] + [(a, b) for a, b in itertools.combinations(conds, 2) if a[0] != b[0]]
    out = {"all trades 2R": ser(F)}
    for cell in cells:
        m = np.logical_and.reduce([F[f + "b"] == v for f, v in cell])
        out["2R " + " & ".join(f"{f}={v}" for f, v in cell)] = ser(F[m])
    return out


def win_days():
    F = _features().merge(pd.read_csv(REEL, parse_dates=["day"])[["day", "r"]], on="day")
    out = {"all trades 3R": ser(F)}
    for f in [f"F{i}" for i in range(1, 11)]:
        for v in sorted(F[f + "b"].unique()):
            out[f"3R {f}={v} only"] = ser(F[F[f + "b"] == v])
    return out


def streaks():
    cwd = os.getcwd()
    os.chdir(os.path.join(NYB, "trades"))
    try:
        ns = defs(os.path.join(NYB, "streaks.py"), "\ndev = (t.day")
    finally:
        os.chdir(cwd)
    t = ns["t"]
    out = {"base (every signal)": ser(t)}
    for k, s in ns["SKIP"].items():
        out["skip if " + k.split(" ", 1)[1]] = ser(t[~s])
    return out


def tokyo():
    import box_newmarkets as bn
    bn.SESS["TKY"] = ("Asia/Tokyo", 510, 540, 600, 900)
    return {f"{m} TKY 3R trend": ser(bn.trades(*data(m), COSTS[m], "TKY")) for m in ("NQ", "ES", "GC", "SI")}


def session_grid():
    ns = defs(os.path.join(NYB, "session_breakouts.py"), "\nd = load(")
    d, tr = data("NQ")
    out = {}
    for sess in ("LDN", "TKY"):
        for (bl, sb, tf, st, k), t in ns["run"](d, tr, sess).items():
            out[f"NQ {sess} box{bl} {sb}m {'trend' if tf else 'nofilt'} stop-{st} {k}R"] = ser(t)
    return out


def one_r():
    out = {}
    for f in glob.glob(os.path.join(NYB, "trades", "ONE_R_DIRECTION_*_TRADES.csv")):
        m = f.split("DIRECTION_")[1][:2]
        t = pd.read_csv(f, parse_dates=["day"])
        for col, lab in (("r0_5", "0.5R"), ("r1", "1R"), ("r3", "3R")):
            out[f"{m} {lab}"] = ser(t, r=col)
            for dcol in [c for c in t.columns if c.startswith("D")]:
                out[f"{m} {lab} {dcol}"] = ser(t[t[dcol] == True], r=col)  # noqa: E712
    return out


def perps():
    import perps_box as pb
    from ny_box_reel import sma_trend
    out = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        d = pb.load(sym)
        tr = sma_trend(d)
        for sess in ("NY", "LDN", "TKY"):
            out[f"{sym[:3]} {sess} 3R trend"] = ser(pb.trades(d, tr, sess))
    return out


def ema():
    base = os.environ.get("EMA_STUDY")
    if not base or not os.path.isdir(base):
        return {}
    t = pd.read_csv(os.path.join(base, "results", "trades_moderate.csv"), parse_dates=["exit_date"])
    out = {s: ser(g, day="exit_date", r="R") for s, g in t.groupby("strategy")}
    for f in glob.glob(os.path.join(base, "results", "s11_trades_moderate_ema12.csv")):
        x = pd.read_csv(f)
        dc = next((c for c in x.columns if "exit" in c and ("date" in c or "time" in c)), None)
        if dc and "R" in x.columns:
            out["S11 NQ intraday (EMA12)"] = ser(x, day=dc, r="R")
    return out


STUDIES = [
    # key, title, verdict (pre-registered), function, min trades, DEV/TEST split
    ("ema", "EMA futures study: 12 daily EMA strategies, 13 futures, 2000-2026 (public repo)",
     "1 of 12 passed narrowly (S06 Triple EMA); R per trade at 0.5% risk; split = 2021 test", ema, 100, pd.Timestamp("2021-01-01")),
    ("phase1", "Phase 1: 5 breakout families x 6 markets x 3 sessions (288 cells)", "0 of 288 pass", phase1, 100, SPLIT),
    ("phase2", "Phase 2: every London breakout on NQ/ES/GC/SI (3,320 cells)", "0 of 3,320 pass", phase2, 100, SPLIT),
    ("ny_box_reel", "NY box rule (box 09:00-09:30 NY, 5m close break, 15m trend, flat 16:00)",
     "NQ 3R trend-filtered SHOWN (+0.161R, P 0.002); ES/GC/SI not", reel, 100, SPLIT),
    ("ny_box_opt", "NY box optimiser (5,184 configs on NQ)", "no config beat the baseline on TEST", opt, 120, SPLIT),
    ("box_newmarkets", "NY box rule on London + Dow", "0 of 5 shown", newmarkets, 100, SPLIT),
    ("narrow_box", "Narrow-box filter replication", "NOT SHOWN (pooled P 0.55)", narrow, 50, SPLIT),
    ("box_limit", "Limit / retest entry vs market entry", "limit entry NOT SHOWN (adverse selection)", limit, 100, SPLIT),
    ("management", "Trade management (partials, break-even, trailing)", "NOT SHOWN", management, 100, SPLIT),
    ("second_edge", "Second NY edge candidates (H1-H3)", "0 of 3 shown", second_edge, 100, SPLIT),
    ("seventy", "70%+ win cells at 1:2 (432 feature cells)", "0 cells reached 70% on DEV", seventy, 50, SPLIT),
    ("win_days", "Which days win (10 features, keep one bucket)", "skip rule NOT SHOWN (P 0.34)", win_days, 50, SPLIT),
    ("streaks", "Streak filters on the NQ box", "skip-after-a-win SHOWN (P 0.016)", streaks, 100, SPLIT),
    ("box_tokyo", "NY box rule at the Tokyo open", "0 of 4 shown", tokyo, 100, SPLIT),
    ("session_breakouts", "London / Tokyo breakout grid on NQ (144 variants)", "0 eligible", session_grid, 100, SPLIT),
    ("one_r_direction", "NY box at 0.5R / 1R with direction filters (incl. strong candle)", "0 of 8 shown", one_r, 100, SPLIT),
    ("perps", "NY box rule on BTC / ETH perps", "0 of 6 shown", perps, 100, SPLIT),
]


def card(key, title, verdict, cands, min_n, split):
    rows = []
    for name, s in cands.items():
        if len(s) >= min_n:
            rows.append(dict(variant=name, **stats(s, split)))
    if not rows:
        return None
    tab = pd.DataFrame(rows).sort_values(["mean_r", "total_r"], ascending=False)
    tab = tab.loc[~tab[["trades", "total_r"]].round(6).duplicated()]  # identical trade lists count once
    top = tab.head(3).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(11, 5.6))
    colors = ["#1f6feb", "#d97706", "#059669"]
    for i, row in top.iterrows():
        s = cands[row.variant]
        ax.plot(s.index, s.cumsum().to_numpy(), color=colors[i], lw=1.6,
                label=f"#{i + 1} {row.variant[:60]}  ({row.mean_r:+.3f}R x {row.trades})")
    ax.axvline(split, color="#888", ls="--", lw=1)
    ax.text(split, ax.get_ylim()[1], " TEST", va="top", color="#666", fontsize=9)
    ax.axhline(0, color="#bbb", lw=0.8)
    ax.set_ylabel("cumulative R (after costs)")
    ax.set_title(f"{title}\nPre-registered verdict: {verdict}   |   top 3 of {len(tab)} variants by mean R, all years (hindsight)",
                 fontsize=10, loc="left")
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, f"{key}.png"), dpi=150)
    plt.close(fig)
    top.insert(0, "study", key)
    top["candidates"] = len(tab)
    return top


def main():
    only = set(sys.argv[1:])
    allrows, md = [], ["# Top 3 per study: equity curves and R stats", "",
                       "Ranking = best mean R per trade over all years among variants with enough trades. That is "
                       "**hindsight**: picking the best of many variants after the fact inflates it. The pre-registered "
                       "verdict on each card is what counts. R = (P&L - costs) / initial risk.", ""]
    for key, title, verdict, fn, min_n, split in STUDIES:
        if only and key not in only:
            continue
        cands = fn()
        top = card(key, title, verdict, cands, min_n, split)
        print(key, "variants", len(cands), "->", "no data" if top is None else "card", flush=True)
        if top is None:
            continue
        allrows.append(top)
        md += [f"## {title}", f"Pre-registered verdict: **{verdict}**. Top 3 of {int(top.candidates[0])} variants "
               f"(>= {min_n} trades).", "", f"![{key}]({key}.png)", "",
               "| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for i, r in top.iterrows():
            md.append(f"| {i + 1} | {r.variant} | {r.trades} | {r.per_year:.0f} | {r.win:.0%} | {r.mean_r:+.3f} | "
                      f"{r.total_r:+.1f} | {r.max_dd_r:.1f} | {r.pf:.2f} | {r.p:.3f} | {r.dev_mean:+.3f} | {r.test_mean:+.3f} |")
        md.append("")
    if allrows:
        pd.concat(allrows).to_csv(os.path.join(OUT, "top3_stats.csv" if not only else "top3_stats_partial.csv"), index=False)
        if not only:
            open(os.path.join(OUT, "TOP3.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
