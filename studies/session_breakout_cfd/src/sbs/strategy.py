"""Opening-range breakout: one trade per session per day, results in R (multiples of the risk taken).

Per day the expensive part (opening range, first breakout bar) is computed once per range length N;
the three exits and three filters reuse it. Everything at bar i uses only bars <= i.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .sessions import Session, session_days

RANGES = (5, 15, 30, 60)
EXITS = ("1R", "2R", "close")
FILTERS = ("none", "prior_dir", "narrow")
ENTRY_WINDOW = 180          # minutes after the range ends
STOP_CAP = 1.5              # x 20-day average range width
SLIPPAGE = 0.25            # extra cost as a fraction of the spread at entry


@dataclass
class Setup:
    day: object
    n: int
    side: int           # +1 long, -1 short
    entry: float
    risk: float         # points
    width: float        # opening-range width
    prior_dir: int      # sign of the previous session's close - open
    path_h: np.ndarray  # highs after entry (to session close)
    path_l: np.ndarray
    last: float         # session close
    cost: float = 0.0   # round-trip cost in points (spread at entry x (1 + slippage))
    median_w: float = 0.0


def exit_result(s: Setup, exit_rule: str) -> float:
    """Gross result in points for one exit rule. Stop is checked before target inside a bar."""
    stop = s.entry - s.side * s.risk
    tgt = None if exit_rule == "close" else s.entry + s.side * s.risk * (1 if exit_rule == "1R" else 2)
    if s.side > 0:
        hit_stop = s.path_l <= stop
        hit_tgt = s.path_h >= tgt if tgt is not None else np.zeros_like(hit_stop)
    else:
        hit_stop = s.path_h >= stop
        hit_tgt = s.path_l <= tgt if tgt is not None else np.zeros_like(hit_stop)
    i_s = np.argmax(hit_stop) if hit_stop.any() else None
    i_t = np.argmax(hit_tgt) if hit_tgt.any() else None
    if i_s is not None and (i_t is None or i_s <= i_t):
        return -s.risk
    if i_t is not None:
        return abs(tgt - s.entry)
    return s.side * (s.last - s.entry)


def setups(bars: pd.DataFrame, session: Session) -> dict[int, list[Setup]]:
    """All breakout setups for every range length N."""
    out = {n: [] for n in RANGES}
    widths = {n: [] for n in RANGES}
    prev_dir = 0
    for day, g in session_days(bars, session):
        o, h, l, c = (g[k].to_numpy() for k in ("open", "high", "low", "close"))
        sp = g["spread"].to_numpy() if "spread" in g else np.zeros(len(g))
        for n in RANGES:
            if len(g) <= n + 1:
                continue
            hi, lo = h[:n].max(), l[:n].min()
            width = hi - lo
            hist = widths[n][-20:]
            widths[n].append(width)
            if len(hist) < 20 or width <= 0:
                continue
            avg_w = float(np.mean(hist))
            window = c[n:n + ENTRY_WINDOW]
            up = np.nonzero(window > hi)[0]
            dn = np.nonzero(window < lo)[0]
            first_up = up[0] if len(up) else None
            first_dn = dn[0] if len(dn) else None
            if first_up is None and first_dn is None:
                continue
            if first_dn is None or (first_up is not None and first_up < first_dn):
                k, side = n + first_up, 1
                entry = c[k]
                risk = entry - lo
            else:
                k, side = n + first_dn, -1
                entry = c[k]
                risk = hi - entry
            risk = min(risk, STOP_CAP * avg_w)
            if risk <= 0:
                continue
            out[n].append(Setup(day, n, side, entry, risk, width, prev_dir,
                                h[k + 1:], l[k + 1:], c[-1],
                                cost=float(sp[k]) * (1 + SLIPPAGE), median_w=float(np.median(hist))))
        prev_dir = int(np.sign(c[-1] - o[0]))
    return out


def trades(all_setups: dict[int, list[Setup]], cost_mult: float = 1.0) -> pd.DataFrame:
    """Every (N, exit, filter) variant as rows of trades with net R."""
    rows = []
    for n, lst in all_setups.items():
        for s in lst:
            keep = {"none": True,
                    "prior_dir": s.prior_dir == s.side,
                    "narrow": s.width < s.median_w}
            for ex in EXITS:
                gross = exit_result(s, ex)
                r = (gross - cost_mult * s.cost) / s.risk
                for f in FILTERS:
                    if keep[f]:
                        rows.append((s.day, n, ex, f, s.side, r))
    df = pd.DataFrame(rows, columns=["day", "n", "exit", "filter", "side", "r"])
    df["day"] = pd.to_datetime(df["day"])
    return df
