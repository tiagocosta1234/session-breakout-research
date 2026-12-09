import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from breakout.stats import bh, summary  # noqa: E402


def test_summary_basic():
    s = summary([1, -1, 2, -1])
    assert s["trades"] == 4 and s["win_rate"] == 0.5 and abs(s["avg_r"] - 0.25) < 1e-12 and s["max_dd"] == -1.0


def test_bh():
    m = bh([0.001, 0.02, 0.03, 0.5], 0.1)
    assert list(m) == [True, True, True, False]
    assert not bh([0.9, 0.8], 0.1).any()
