"""Download Binance USD-M perpetual 1-minute klines (public data.binance.vision) into data/raw."""
import os
import sys
import urllib.request

RAW = os.environ.get("BREAKOUT_DATA", os.path.join(os.path.dirname(__file__), "..", "data", "raw"))
for sym in ("BTCUSDT", "ETHUSDT"):
    for y in range(2020, 2027):
        for m in range(1, 13):
            if (y, m) > (2026, 11):
                break
            f = f"{sym}-1m-{y}-{m:02d}.zip"
            out = os.path.join(RAW, f)
            if os.path.exists(out):
                continue
            url = f"https://data.binance.vision/data/futures/um/monthly/klines/{sym}/1m/{f}"
            try:
                urllib.request.urlretrieve(url, out)
            except Exception as e:  # missing months are skipped
                print("skip", f, e, file=sys.stderr)
