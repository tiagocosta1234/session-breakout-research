"""1-minute candles: Dukascopy downloader, plus the loader used by the study.

The study itself runs on broker bid/ask history (scripts/import_cfd.py, see docs/PLAN.md
revision 1.1); the Dukascopy downloader is kept for anyone extending the history further back.

Usage:
    python scripts/download.py NQ 2013-01-01 2026-11-25

The public datafeed serves one LZMA-compressed binary file per instrument and day. Each record is
24 bytes, big-endian: seconds from midnight UTC, open, close, low, high (ints scaled by the
instrument's point value) and volume (float). Months in the URL are zero-based.
"""
from __future__ import annotations

import datetime as dt
import lzma
import struct
import time
import urllib.request
from pathlib import Path

import pandas as pd

FEED = "https://datafeed.dukascopy.com/datafeed/{sym}/{y}/{m:02d}/{d:02d}/BID_candles_min_1.bi5"
RECORD = struct.Struct(">5if")

MARKETS = {
    # code: (dukascopy symbol, price divisor)
    "NQ": ("USATECHIDXUSD", 1000.0),
    "ES": ("USA500IDXUSD", 1000.0),
    "DAX": ("DEUIDXEUR", 1000.0),
    "GC": ("XAUUSD", 1000.0),
}

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"


def parse_bi5(blob: bytes, day: dt.date, divisor: float) -> pd.DataFrame:
    """Decode one day of candles into a UTC-indexed OHLCV frame."""
    if not blob:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    data = lzma.decompress(blob)
    rows = [RECORD.unpack_from(data, i) for i in range(0, len(data) - len(data) % RECORD.size, RECORD.size)]
    df = pd.DataFrame(rows, columns=["sec", "open", "close", "low", "high", "volume"])
    df.index = pd.Timestamp(day, tz="UTC") + pd.to_timedelta(df.pop("sec"), unit="s")
    df[["open", "high", "low", "close"]] = df[["open", "high", "low", "close"]] / divisor
    return df[["open", "high", "low", "close", "volume"]]


def fetch_day(sym: str, day: dt.date, retries: int = 3) -> bytes | None:
    url = FEED.format(sym=sym, y=day.year, m=day.month - 1, d=day.day)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return None


def download(code: str, start: dt.date, end: dt.date, pause: float = 0.3) -> Path:
    """Download weekdays in [start, end] into one parquet per year. Resumes where it stopped."""
    sym, div = MARKETS[code]
    out_dir = RAW / code
    out_dir.mkdir(parents=True, exist_ok=True)
    for year in range(start.year, end.year + 1):
        path = out_dir / f"{year}.parquet"
        have = pd.read_parquet(path) if path.exists() else None
        done = set(have.index.date) if have is not None else set()
        a, b = max(start, dt.date(year, 1, 1)), min(end, dt.date(year, 12, 31))
        days = [a + dt.timedelta(k) for k in range((b - a).days + 1)]
        todo = [d for d in days if d.weekday() < 5 and d not in done]
        parts = []
        for i, d in enumerate(todo, 1):
            blob = fetch_day(sym, d)
            if blob is not None:
                parts.append(parse_bi5(blob, d, div))
            time.sleep(pause)
            if i % 50 == 0 or i == len(todo):
                frames = ([have] if have is not None else []) + [p for p in parts if len(p)]
                if frames:
                    have = pd.concat(frames).sort_index()
                    have = have[~have.index.duplicated()]
                    have.to_parquet(path)
                parts = []
                print(f"{code} {year}: {i}/{len(todo)} days", flush=True)
    return out_dir


def load(code: str, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    """All cached years for one market, UTC index, optionally sliced."""
    files = sorted((RAW / code).glob("*.parquet"))
    if not files:
        raise FileNotFoundError(f"no data for {code}; run scripts/download.py {code} ...")
    df = pd.concat(pd.read_parquet(f) for f in files).sort_index()
    df = df[~df.index.duplicated()]
    return df.loc[start:end] if (start or end) else df
