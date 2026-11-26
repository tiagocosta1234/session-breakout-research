import numpy as np

from sbs.strategy import Setup, exit_result


def _setup(side, path_h, path_l, last, entry=100.0, risk=10.0):
    return Setup(day=None, n=5, side=side, entry=entry, risk=risk, width=10.0, prior_dir=0,
                 path_h=np.array(path_h, float), path_l=np.array(path_l, float), last=last)


def test_long_target_then_stop_counts_target():
    s = _setup(1, [111, 105], [99, 85], 90)
    assert exit_result(s, "1R") == 10.0


def test_long_stop_first_wins_ties_inside_a_bar():
    s = _setup(1, [121], [89], 100)       # one bar touches both
    assert exit_result(s, "2R") == -10.0


def test_short_close_exit_uses_session_close():
    s = _setup(-1, [104, 103], [96, 95], 97)
    assert exit_result(s, "close") == 3.0


def test_no_lookahead_path_starts_after_entry_bar():
    # the entry bar itself is not part of the path: a huge entry-bar wick must not stop us out
    s = _setup(1, [101, 102], [99, 98], 102)
    assert exit_result(s, "close") == 2.0
