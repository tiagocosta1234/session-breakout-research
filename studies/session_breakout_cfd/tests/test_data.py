import datetime as dt
import lzma
import struct

import pandas as pd

from sbs.data import RECORD, parse_bi5
from sbs.sessions import SESSIONS, session_days


def _blob(rows):
    return lzma.compress(b"".join(RECORD.pack(*r) for r in rows), format=lzma.FORMAT_ALONE)


def test_parse_bi5_scales_and_orders_columns():
    # sec, open, close, low, high, volume
    blob = _blob([(0, 15000_000, 15010_000, 14990_000, 15020_000, 1.5),
                  (60, 15010_000, 15005_000, 15000_000, 15012_000, 0.5)])
    df = parse_bi5(blob, dt.date(2024, 3, 4), 1000.0)
    assert list(df.columns) == ["open", "high", "low", "close", "volume"]
    assert df.index[0] == pd.Timestamp("2024-03-04 00:00", tz="UTC")
    assert df.iloc[0]["high"] == 15020.0 and df.iloc[0]["low"] == 14990.0
    assert df.iloc[1]["close"] == 15005.0


def test_parse_empty_day():
    assert parse_bi5(b"", dt.date(2024, 3, 4), 1000.0).empty


def test_newyork_open_follows_daylight_saving():
    # 9:30 New York is 14:30 UTC in winter and 13:30 UTC in summer
    idx = pd.date_range("2024-01-08 14:00", periods=120, freq="1min", tz="UTC").append(
        pd.date_range("2024-07-08 13:00", periods=120, freq="1min", tz="UTC"))
    bars = pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0}, index=idx)
    firsts = [g.index[0].tz_convert("UTC").strftime("%H:%M") for _, g in session_days(bars, SESSIONS["newyork"])]
    assert firsts == ["14:30", "13:30"]
