"""Phase 2 (docs/PLAN_LONDON.md): all London breakout cells on NQ, ES, GC, SI, then the two-stage test."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from breakout.data import load  # noqa: E402
from breakout.engine import trend_up  # noqa: E402
from breakout.london import KS, TZ, grid, signals, sim  # noqa: E402
from breakout.specs import DEV_END, SYMBOLS, TEST_SPLIT  # noqa: E402
from breakout.stats import bh, summary  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "results", "london")
os.makedirs(OUT, exist_ok=True)
SC_OK = ("_c5", "FADE_", "SQZ_")
rows = []
for sym in ("NQ", "ES", "GC", "SI"):
    _, _, cost, _ = SYMBOLS[sym]
    d = load(sym)
    up = trend_up(d)
    up_t, up_v = up.index.values, up.to_numpy()
    days, G = grid(d)
    recs = []
    for i, atr, name, start, s, px, stop, fill, sc in signals(days, G):
        t_loc = days[i].tz_localize(TZ) + pd.Timedelta(minutes=int(start))
        j = np.searchsorted(up_t, t_loc.tz_convert("UTC").to_datetime64(), side="right") - 1
        tr = j >= 0 and bool(up_v[j]) == (s == 1)
        for st, sp in (("st", stop), ("at", px - s * 0.3 * atr if atr else None)):
            if sp is None:
                continue
            r = sim(G, i, int(start), s, px, sp, fill, cost)
            if r is None:
                continue
            for k, (rn, rg, r2) in r.items():
                recs.append((days[i], name, st, str(k), tr, sc, rn, rg, r2))
    t = pd.DataFrame(recs, columns=["day", "sig", "stop", "k", "tr", "sc", "r", "r_gross", "r_2x"])
    t.to_csv(os.path.join(OUT, f"trades_{sym}.csv.gz"), index=False, compression="gzip")
    for (sig, st, k), g in t.groupby(["sig", "stop", "k"]):
        filts = [("none", g), ("tr", g[g.tr])]
        if any(x in sig for x in SC_OK):
            filts.append(("sc", g[g.sc == True]))  # noqa: E712
        for f, x in filts:
            dev, ts = x[x.day <= DEV_END], x[x.day > DEV_END]
            sd, s2 = summary(dev.r), summary(ts.r)
            rows.append(dict(cell=f"{sym}|{sig}|{st}|k{k}|{f}", symbol=sym, sig=sig, family=sig.split("_")[0].rstrip("0123456789."),
                             stop=st, k=k, filt=f, dev_trades=sd["trades"], dev_win=sd["win_rate"], dev_avg_r=sd["avg_r"], dev_p=sd["p"],
                             test_trades=s2["trades"], test_win=s2["win_rate"], test_avg_r=s2["avg_r"], test_p=s2["p"],
                             test_h1=ts[ts.day < TEST_SPLIT].r.mean(), test_h2=ts[ts.day >= TEST_SPLIT].r.mean(),
                             test_avg_r_2x=ts.r_2x.mean(), all_gross=x.r_gross.mean()))
    print(sym, "days", len(days), "trade rows", len(t), flush=True)

v = pd.DataFrame(rows)
v["bh"] = bh(v.dev_p, 0.10)
v["stage1"] = v.bh & (v.dev_avg_r >= 0.05) & (v.dev_trades >= 100)
v[[c for c in v.columns if not c.startswith("test_") and c != "all_gross"]].to_csv(os.path.join(OUT, "dev_stage.csv"), index=False)
m = max(int(v.stage1.sum()), 1)
v["pass"] = v.stage1 & (v.test_avg_r >= 0.10) & (v.test_p <= 0.05 / m) & (v.test_h1 > 0) & (v.test_h2 > 0) & (v.test_avg_r_2x > 0)
v["verdict"] = np.where(v["pass"], "PASS", np.where(v.stage1, "NOT SHOWN", "no DEV evidence"))
v.to_csv(os.path.join(OUT, "verdicts.csv"), index=False)
print(f"cells {len(v)}; DEV P<=0.05: {(v.dev_p <= 0.05).sum()}; stage 1 survivors {int(v.stage1.sum())}; PASS {int(v['pass'].sum())}")
