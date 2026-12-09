"""Run the full pre-registered study (docs/PLAN.md, revision 1.1).

    python scripts/run_study.py            # train + validation only, test stays locked
    python scripts/run_study.py --open-test

Writes results/variants.csv (train + validation for all 216 variants) and, with --open-test,
results/test.csv for the variants that passed every train/validation criterion.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sbs.data import load  # noqa: E402
from sbs.sessions import PAIRS, SESSIONS  # noqa: E402
from sbs.strategy import EXITS, FILTERS, RANGES, setups, trades  # noqa: E402

SPLITS = {"train": ("2021-10-01", "2023-12-31"), "validation": ("2024-01-01", "2024-12-31"),
          "test": ("2025-01-01", "2026-10-31")}
T_TRAIN, T_VAL, MIN_TEST, MAX_YEAR_SHARE = 3.3, 2.0, 150, 0.40
OUT = ROOT / "results"


def split_of(day):
    for k, (a, b) in SPLITS.items():
        if pd.Timestamp(a) <= day <= pd.Timestamp(b):
            return k
    return None


def stats(r: pd.Series) -> dict:
    n = len(r)
    if n < 2:
        return dict(n=n, mean=np.nan, t=np.nan, win=np.nan, total=r.sum())
    return dict(n=n, mean=r.mean(), t=r.mean() / (r.std(ddof=1) / np.sqrt(n)), win=(r > 0).mean(), total=r.sum())


def neighbours(n, ex, f):
    out = []
    ri, ei = RANGES.index(n), EXITS.index(ex)
    for j in (ri - 1, ri + 1):
        if 0 <= j < len(RANGES):
            out.append((RANGES[j], ex, f))
    for j in (ei - 1, ei + 1):
        if 0 <= j < len(EXITS):
            out.append((n, EXITS[j], f))
    return out


def main(open_test: bool):
    OUT.mkdir(exist_ok=True)
    rows, test_rows, all_trades = [], [], []
    for market, sess in PAIRS:
        bars = load(market)
        st = setups(bars, SESSIONS[sess])
        t1, t2 = trades(st, 1.0), trades(st, 2.0)
        for t in (t1, t2):
            t["split"] = t["day"].map(split_of)
        t1["market"], t1["session"] = market, sess
        all_trades.append(t1)
        train_mean = {}
        for (n, ex, f), g in t1.groupby(["n", "exit", "filter"]):
            train_mean[(n, ex, f)] = g.loc[g.split == "train", "r"].mean()
        for (n, ex, f), g in t1.groupby(["n", "exit", "filter"]):
            tr, va = g[g.split == "train"].r, g[g.split == "validation"].r
            g2 = t2[(t2.n == n) & (t2.exit == ex) & (t2["filter"] == f) & t2.split.isin(["train", "validation"])]
            nb = [train_mean.get(k, np.nan) for k in neighbours(n, ex, f)]
            tv = g[g.split.isin(["train", "validation"])]
            by_year = tv.groupby(tv.day.dt.year).r.sum()
            pos_total = by_year[by_year > 0].sum()
            year_share = (by_year.max() / pos_total) if pos_total > 0 else np.nan
            s_tr, s_va = stats(tr), stats(va)
            c1 = s_tr["mean"] > 0 and s_tr["t"] >= T_TRAIN
            c2 = s_va["mean"] > 0 and s_va["t"] >= T_VAL
            c4 = g2.r.mean() > 0
            c5 = sum(x > 0 for x in nb if not np.isnan(x)) >= min(3, len(nb))
            c6 = bool(year_share <= MAX_YEAR_SHARE) if not np.isnan(year_share) else False
            row = dict(market=market, session=sess, n=n, exit=ex, filter=f,
                       train_n=s_tr["n"], train_mean=s_tr["mean"], train_t=s_tr["t"], train_win=s_tr["win"],
                       val_n=s_va["n"], val_mean=s_va["mean"], val_t=s_va["t"],
                       cost2x_mean=g2.r.mean(), neighbours_pos=f"{sum(x > 0 for x in nb if not np.isnan(x))}/{len(nb)}",
                       max_year_share=year_share, c1=c1, c2=c2, c4=c4, c5=c5, c6=c6,
                       passed_pre_test=all([c1, c2, c4, c5, c6]))
            rows.append(row)
            if open_test and row["passed_pre_test"]:
                te = stats(g[g.split == "test"].r)
                test_rows.append(dict(row, test_n=te["n"], test_mean=te["mean"], test_t=te["t"],
                                      c3=te["mean"] > 0 and te["n"] >= MIN_TEST))
        print(f"{market} {sess}: {len(t1[t1['filter'] == 'none']) // len(EXITS)} breakout days", flush=True)
    v = pd.DataFrame(rows)
    v.to_csv(OUT / "variants.csv", index=False)
    pd.concat(all_trades).to_parquet(OUT / "trades.parquet")
    print("\nVariants passing each criterion (of", len(v), "):",
          {c: int(v[c].sum()) for c in ["c1", "c2", "c4", "c5", "c6", "passed_pre_test"]})
    if open_test:
        pd.DataFrame(test_rows).to_csv(OUT / "test.csv", index=False)
        print("Test opened for", len(test_rows), "variants")


if __name__ == "__main__":
    main("--open-test" in sys.argv)
