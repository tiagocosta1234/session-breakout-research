"""Small, tested statistics helpers."""
import math

import numpy as np


def summary(r):
    r = np.asarray(r, dtype=float)
    n = len(r)
    if n == 0:
        return dict(trades=0, win_rate=np.nan, avg_r=np.nan, t=np.nan, p=np.nan, max_dd=np.nan)
    eq = np.cumsum(r)
    dd = float((eq - np.maximum.accumulate(np.r_[0.0, eq])[1:]).min())
    sd = r.std(ddof=1) if n > 1 else np.nan
    t = float(r.mean() / sd * math.sqrt(n)) if sd and sd > 0 else np.nan
    return dict(trades=n, win_rate=float((r > 0).mean()), avg_r=float(r.mean()), t=t, p=p_one_sided(t, n), max_dd=min(dd, 0.0))


def p_one_sided(t, n):
    """P(mean <= 0) from a t statistic (normal approximation, fine for n >= 30; Student-t via scipy if present)."""
    if t is None or np.isnan(t):
        return np.nan
    try:
        from scipy.stats import t as tdist
        return float(tdist.sf(t, n - 1))
    except ImportError:
        return float(0.5 * math.erfc(t / math.sqrt(2)))


def bh(pvals, q):
    """Benjamini-Hochberg: boolean mask of discoveries at level q."""
    p = np.asarray(pvals, dtype=float)
    p = np.where(np.isnan(p), 1.0, p)
    m = len(p)
    order = np.argsort(p)
    thresh = q * np.arange(1, m + 1) / m
    ok = p[order] <= thresh
    k = np.max(np.nonzero(ok)[0]) + 1 if ok.any() else 0
    mask = np.zeros(m, bool)
    mask[order[:k]] = True
    return mask
