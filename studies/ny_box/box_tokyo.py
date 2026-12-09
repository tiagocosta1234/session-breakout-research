"""Frozen box rule on the Tokyo session. Rules: PREREG_BOX_TOKYO.md (hashed 2026-12-08 21:10 UTC before this ran)."""
import pandas as pd
import box_newmarkets as bn
from ny_box_reel import load, sma_trend

bn.SESS["TKY"] = ("Asia/Tokyo", 510, 540, 600, 900)
COSTS = {"NQ": 1.0, "ES": 0.75, "GC": 0.32, "SI": 0.008}
nq_ny = pd.read_csv("NY_BOX_REEL_NQ_TRADES.csv", parse_dates=["day"]).set_index("day").r
L = []
for h, m in (("T1", "NQ"), ("T2", "ES"), ("T3", "GC"), ("T4", "SI")):
    d = load(m)
    t = bn.trades(d, sma_trend(d), COSTS[m], "TKY")
    ok, line = bn.summ(t, f"{h} {m} TKY", 5)
    r = t.set_index("day").r
    j = pd.concat([r, nq_ny], axis=1, join="inner")
    L.append(line + f"\n    corr w/ NQ NY daily R {j.iloc[:, 0].corr(j.iloc[:, 1]):+.2f}; same-day overlap {len(j)} days")
    print(L[-1], flush=True)
open("BOX_TOKYO_OUTPUT.txt", "w").write("\n".join(L) + "\n")
