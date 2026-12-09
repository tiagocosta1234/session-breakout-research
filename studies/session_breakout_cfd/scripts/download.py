"""python scripts/download.py NQ 2013-01-01 2026-11-25   (or: all 2013-01-01 2026-11-25)"""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sbs.data import MARKETS, download  # noqa: E402

if __name__ == "__main__":
    code, a, b = sys.argv[1], dt.date.fromisoformat(sys.argv[2]), dt.date.fromisoformat(sys.argv[3])
    for c in (MARKETS if code == "all" else [code]):
        download(c, a, b)
