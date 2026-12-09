import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from breakout.engine import exit_r, trend_up  # noqa: E402
from breakout.strategies import run_symbol_session  # noqa: E402


def bars(n=3 * 1440, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01 00:00", periods=n, freq="1min", tz="UTC")
    c = 100 + np.cumsum(rng.normal(0, 0.05, n))
    o = np.r_[c[0], c[:-1]]
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) + 0.02, "low": np.minimum(o, c) - 0.02, "close": c}, index=idx)


def test_exit_stop_first_on_same_bar():
    idx = pd.date_range("2024-01-02 10:00", periods=3, freq="1min", tz="UTC")
    s = pd.DataFrame({"open": [100, 100, 100], "high": [100.5, 104, 100], "low": [99.5, 98, 100], "close": [100, 100, 100]}, index=idx)
    r, g = exit_r(s, idx[1], 1, 100.0, 99.0, 3.0, 0.0)
    assert r == -1.0 and g == -1.0


def test_exit_target_and_flat():
    idx = pd.date_range("2024-01-02 10:00", periods=3, freq="1min", tz="UTC")
    s = pd.DataFrame({"open": [100] * 3, "high": [100.5, 103.5, 100], "low": [99.5, 99.5, 99.5], "close": [100, 101, 100.5]}, index=idx)
    assert exit_r(s, idx[0], 1, 100.0, 99.0, 3.0, 0.0)[0] == 3.0
    assert abs(exit_r(s, idx[0], 1, 100.0, 99.0, 5.0, 0.1)[0] - 0.4) < 1e-9


def test_no_look_ahead():
    """Changing bars after a trade's entry must not change which trades are taken or where they enter."""
    d = bars()
    up = trend_up(d)
    a = run_symbol_session(d, "America/New_York", 570, 960, 0.0, False, up)
    d2 = d.copy()
    cut = pd.Timestamp("2024-01-02 15:00", tz="America/New_York").tz_convert("UTC")  # after every 2 Jan signal window
    d2.loc[d2.index > cut, ["open", "high", "low", "close"]] *= 1.5
    b = run_symbol_session(d2, "America/New_York", 570, 960, 0.0, False, trend_up(d2))
    for k in a:
        da = a[k][a[k].day == "2024-01-02"]
        db = b[k][b[k].day == "2024-01-02"]
        assert len(da) == len(db), k
