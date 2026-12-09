"""Run all 288 cells (6 symbols x 3 sessions x 16 variants), then the two-stage test of docs/PLAN.md."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from breakout.data import load  # noqa: E402
from breakout.engine import trend_up  # noqa: E402
from breakout.specs import DEV_END, SESSIONS, SYMBOLS, TEST_SPLIT  # noqa: E402
from breakout.stats import bh, summary  # noqa: E402
from breakout.strategies import run_symbol_session  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "results")
os.makedirs(os.path.join(OUT, "trades"), exist_ok=True)
rows, trades = [], {}
for sym, (_, _, cost, pct) in SYMBOLS.items():
    d = load(sym)
    up = trend_up(d)
    for sess, (tz, op, fl) in SESSIONS.items():
        res = run_symbol_session(d, tz, op, fl, cost, pct, up)
        for v, t in res.items():
            cell = f"{sym}|{sess}|{v}"
            trades[cell] = t
            t.to_csv(os.path.join(OUT, "trades", cell.replace("|", "_") + ".csv"), index=False)
            dev = t[t.day <= DEV_END]
            sd = summary(dev.r)
            rows.append(dict(cell=cell, symbol=sym, session=sess, family=v.split("_")[0], variant=v,
                             dev_trades=sd["trades"], dev_win=sd["win_rate"], dev_avg_r=sd["avg_r"], dev_p=sd["p"]))
        print(sym, sess, "done", flush=True)

dev = pd.DataFrame(rows)
dev["bh"] = bh(dev.dev_p, 0.10)
dev["stage1"] = dev.bh & (dev.dev_avg_r >= 0.05) & (dev.dev_trades >= 100)
dev.to_csv(os.path.join(OUT, "dev_stage.csv"), index=False)  # frozen before TEST is read
surv = dev[dev.stage1]
m = max(len(surv), 1)

out = []
for _, row in dev.iterrows():
    t = trades[row.cell]
    ts = t[t.day > DEV_END]
    s = summary(ts.r)
    h1, h2 = ts[ts.day < TEST_SPLIT].r.mean(), ts[ts.day >= TEST_SPLIT].r.mean()
    passed = bool(row.stage1 and s["avg_r"] >= 0.10 and s["p"] <= 0.05 / m and h1 > 0 and h2 > 0 and ts.r_2x.mean() > 0)
    out.append(dict(row.to_dict(), test_trades=s["trades"], test_win=s["win_rate"], test_avg_r=s["avg_r"], test_p=s["p"],
                    test_max_dd=s["max_dd"], test_h1=h1, test_h2=h2, test_avg_r_2x=ts.r_2x.mean(),
                    all_avg_r=t.r.mean() if len(t) else np.nan, all_gross=t.r_gross.mean() if len(t) else np.nan,
                    verdict="PASS" if passed else ("NOT SHOWN" if row.stage1 else "no DEV evidence")))
v = pd.DataFrame(out)
v.to_csv(os.path.join(OUT, "verdicts.csv"), index=False)
print(f"stage 1 survivors: {len(surv)} of {len(dev)}; passes: {(v.verdict == 'PASS').sum()}")
print(v[v.stage1][["cell", "dev_avg_r", "dev_p", "test_trades", "test_avg_r", "test_p", "test_h1", "test_h2", "verdict"]].to_string(index=False))
