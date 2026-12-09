"""Figures and summary tables from results/verdicts.csv and results/trades/."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "results")
FIG = os.path.join(OUT, "figures")
v = pd.read_csv(os.path.join(OUT, "verdicts.csv"))
SYMS = ["NQ", "ES", "GC", "SI", "BTC", "ETH"]
SESS = ["TKY", "LDN", "NY"]
FAMS = ["B1", "B2", "B3", "B4", "B5"]
NAMES = {"B1": "pre-open box", "B2": "opening range", "B3": "prior-session range", "B4": "volatility (open ± k·ATR)", "B5": "intraday Donchian"}

# 1. mean R over all years, averaged over each family's variants, per symbol x session
fig, axs = plt.subplots(1, 5, figsize=(17, 3.8), sharey=True)
for ax, f in zip(axs, FAMS):
    g = v[v.family == f].groupby(["symbol", "session"]).all_avg_r.mean().unstack().reindex(index=SYMS, columns=SESS)
    im = ax.imshow(g.values, cmap="RdBu", vmin=-0.3, vmax=0.3)
    ax.set_xticks(range(3), SESS); ax.set_yticks(range(6), SYMS); ax.set_title(f"{f} {NAMES[f]}", fontsize=9)
    for i in range(6):
        for j in range(3):
            ax.text(j, i, f"{g.values[i, j]:+.2f}", ha="center", va="center", fontsize=8)
fig.colorbar(im, ax=axs, shrink=0.8, label="mean R per trade after costs")
fig.suptitle("Average R per trade after costs, all years (mean over each family's variants)")
fig.savefig(os.path.join(FIG, "heatmap_family.png"), dpi=130, bbox_inches="tight"); plt.close(fig)

# 2. DEV vs TEST mean R per cell (does in-sample predict out-of-sample?)
fig, ax = plt.subplots(figsize=(6.5, 5.5))
for f, c in zip(FAMS, ["C0", "C1", "C2", "C3", "C4"]):
    x = v[v.family == f]
    ax.scatter(x.dev_avg_r, x.test_avg_r, s=14, c=c, label=f, alpha=0.7)
s1 = v[v.stage1]
ax.scatter(s1.dev_avg_r, s1.test_avg_r, s=80, facecolors="none", edgecolors="k", label="stage-1 survivor")
ax.axhline(0, c="grey", lw=0.7); ax.axvline(0, c="grey", lw=0.7)
rho = v[["dev_avg_r", "test_avg_r"]].corr(method="spearman").iloc[0, 1]
ax.set_xlabel("DEV mean R (to 2022)"); ax.set_ylabel("TEST mean R (2023-26)")
ax.set_title(f"288 cells: DEV vs TEST (Spearman {rho:+.2f})"); ax.legend(fontsize=8)
fig.savefig(os.path.join(FIG, "dev_vs_test.png"), dpi=130, bbox_inches="tight"); plt.close(fig)

# 3. equity curves (cumulative R) of the stage-1 survivors, or the DEV top 6 if there are fewer than 2
pick = s1 if len(s1) >= 2 else v.sort_values("dev_avg_r", ascending=False).head(6)
fig, ax = plt.subplots(figsize=(9, 4.5))
for _, r in pick.iterrows():
    t = pd.read_csv(os.path.join(OUT, "trades", r.cell.replace("|", "_") + ".csv"), parse_dates=["day"])
    ax.plot(t.day, t.r.cumsum(), lw=1.2, label=f"{r.cell} ({r.verdict})")
ax.axvline(pd.Timestamp("2023-01-01"), c="k", ls="--", lw=0.8); ax.text(pd.Timestamp("2023-02-01"), ax.get_ylim()[1] * 0.9, "TEST →", fontsize=8)
ax.set_ylabel("cumulative R after costs"); ax.legend(fontsize=7); ax.set_title("Stage-1 survivors (or DEV best), DEV then TEST")
fig.savefig(os.path.join(FIG, "equity_curves.png"), dpi=130, bbox_inches="tight"); plt.close(fig)

# 4. tables
tab = v.groupby("family").agg(cells=("cell", "size"), mean_r_all=("all_avg_r", "mean"), gross_r_all=("all_gross", "mean"),
                              positive_cells=("all_avg_r", lambda x: int((x > 0).sum())))
by_sym = v.groupby("symbol").agg(mean_r_all=("all_avg_r", "mean"), gross_r_all=("all_gross", "mean"), positive_cells=("all_avg_r", lambda x: int((x > 0).sum())))
by_sess = v.groupby("session").agg(mean_r_all=("all_avg_r", "mean"), gross_r_all=("all_gross", "mean"), positive_cells=("all_avg_r", lambda x: int((x > 0).sum())))
with open(os.path.join(OUT, "report_tables.md"), "w") as f:
    f.write("## By family\n\n" + tab.round(3).to_markdown() + "\n\n## By symbol\n\n" + by_sym.round(3).to_markdown()
            + "\n\n## By session\n\n" + by_sess.round(3).to_markdown()
            + "\n\n## Stage-1 survivors (DEV BH q=0.10)\n\n"
            + (s1[["cell", "dev_trades", "dev_avg_r", "dev_p", "test_trades", "test_win", "test_avg_r", "test_p", "test_h1", "test_h2", "test_avg_r_2x", "verdict"]].round(3).to_markdown(index=False) if len(s1) else "None.")
            + "\n\n## DEV top 10 cells\n\n" + v.sort_values("dev_avg_r", ascending=False).head(10)[["cell", "dev_trades", "dev_avg_r", "dev_p", "test_avg_r", "test_p", "verdict"]].round(3).to_markdown(index=False) + "\n")
print(open(os.path.join(OUT, "report_tables.md")).read())
