"""Convert a broker 1-minute bid/ask export into the study's format.

    python scripts/import_cfd.py path/to/US100_1.parquet NQ

Input columns: t (server epoch seconds), bo bh bl bc (bid OHLC), ao ah al ac (ask OHLC).
Server clock = New York + 7 h (see docs/PLAN.md, revision 1.1). Output: data/raw/<code>/cfd.parquet
with a UTC index, bid OHLC and the spread (ask close - bid close) of every bar.
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def convert(src: str) -> pd.DataFrame:
    d = pd.read_parquet(src)
    server = pd.to_datetime(d["t"], unit="s")
    ny_wall = server - pd.Timedelta(hours=7)
    idx = pd.DatetimeIndex(ny_wall).tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT")
    out = pd.DataFrame({"open": d["bo"].to_numpy(), "high": d["bh"].to_numpy(), "low": d["bl"].to_numpy(),
                        "close": d["bc"].to_numpy(), "spread": (d["ac"] - d["bc"]).to_numpy()}, index=idx)
    out = out[out.index.notna()]
    out.index = out.index.tz_convert("UTC")
    out = out[~out.index.duplicated()].sort_index()
    out["spread"] = out["spread"].clip(lower=0)
    return out


if __name__ == "__main__":
    src, code = sys.argv[1], sys.argv[2]
    out_dir = ROOT / "data" / "raw" / code
    out_dir.mkdir(parents=True, exist_ok=True)
    df = convert(src)
    df.to_parquet(out_dir / "cfd.parquet")
    print(code, len(df), df.index[0], df.index[-1], "median spread", round(df.spread.median(), 3))
