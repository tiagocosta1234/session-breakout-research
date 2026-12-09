"""Load 1-minute OHLC bars as a UTC-indexed DataFrame (open, high, low, close)."""
import glob
import io
import os
import zipfile

import numpy as np
import pandas as pd

from .specs import SYMBOLS

RAW = os.environ.get("BREAKOUT_DATA", os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw"))


def load_cme(path):
    d = pd.read_parquet(path, columns=["ts", "open", "high", "low", "close"]).set_index("ts").sort_index()
    if d.index.tz is None:
        d.index = d.index.tz_localize("UTC")
    return d.tz_convert("UTC")


def load_binance(stem, raw=RAW):
    cache = os.path.join(raw, f"{stem}.parquet")
    if os.path.exists(cache):
        return pd.read_parquet(cache)
    parts = []
    for f in sorted(glob.glob(os.path.join(raw, f"{stem}-1m-*.zip"))):
        with zipfile.ZipFile(f) as z:
            x = pd.read_csv(io.StringIO(z.read(z.namelist()[0]).decode()), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False)
        parts.append(x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float))
    if not parts:
        raise FileNotFoundError(f"no {stem} zips in {raw}; run scripts/fetch_binance.py")
    x = pd.concat(parts)
    t = x[0].to_numpy()
    t = np.where(t > 1e14, t / 1000, t)  # a few newer files use microseconds
    d = pd.DataFrame({"open": x[1].values, "high": x[2].values, "low": x[3].values, "close": x[4].values},
                     index=pd.to_datetime(t, unit="ms", utc=True))
    d = d[~d.index.duplicated()].sort_index()
    d.index.name = "ts"
    d.to_parquet(cache)
    return d


def load(symbol, raw=RAW):
    src, stem, _, _ = SYMBOLS[symbol]
    if src == "cme":
        return load_cme(os.path.join(raw, f"{stem}.parquet"))
    return load_binance(stem, raw)
