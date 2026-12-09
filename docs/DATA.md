# Data

- **CME futures (NQ, ES, GC, SI):** 1-minute OHLC, continuous front month, Databento (CME Globex MDP 3.0), 2019-10 .. 2026-09.
  Databento's licence does not allow redistribution, so the files are not in this repository. Put
  `futures_{NQ,ES,GC,SI}.F_1m.parquet` (columns `ts, open, high, low, close`, `ts` in UTC) in `data/raw/`.
- **Crypto perps (BTCUSDT, ETHUSDT):** Binance USD-M 1-minute klines from the public archive data.binance.vision,
  2020-01 .. 2026-11. `python scripts/fetch_binance.py` downloads them into `data/raw/`.
- Set `BREAKOUT_DATA` to use another folder.
- Sessions are cut in local time with `zoneinfo`, so daylight-saving shifts are handled; a session-day needs at least 75% of its
  1-minute bars (this drops most holidays and early closes).
