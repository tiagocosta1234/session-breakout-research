# PREREG: frozen NY-box rule on crypto perps (Kami 8 Dec 2026: "lets build a perps algorithmic trading system")
Registered 2026-12-08 before any data download or run. Earlier crypto work (ledger 2036-2038, Rounds 139/142/154/334-336)
found no edge in BTC 1m/1h signals, ML, TSMOM or weekend gaps; the box rule has never been run on crypto.

## Data
Binance USD-M perpetuals 1-minute klines (data.binance.vision, monthly zips), BTCUSDT and ETHUSDT, 2020-01..2026-11.
Times converted to America/New_York (and the other session zones below). Weekdays only (same as the NQ rule).

## Frozen rule (unchanged from PREREG_NY_BOX_REEL.md / PREREG_BOX_NEWMARKETS.md; code reuses box_newmarkets.trades)
Box = high/low of the 30 min before the session open (>= 25 1m bars). From the open, 5m candles; the first 5m candle that
CLOSES outside the box = entry at that close in the break direction; last eligible candle closes 60 min after the open.
15m SMA50 vs SMA200 (last completed 15m bar, 24h bars) must agree with the side, else no trade that day.
Stop = other side of the box, target 3R, same-bar stop+target -> stop, else flat at the session close. One trade a day.

## Costs (in price units per trade, deducted before R)
Taker fee 0.05% a side + 0.02% slippage a side + 0.01% funding allowance = 0.15% of the entry price a round trip.

## Tests (6 hypotheses, Bonferroni)
- P1 BTC NY (box 09:00-09:30 NY, signals by 10:30, flat 16:00 NY), P2 ETH NY
- P3 BTC LDN, P4 ETH LDN (box 07:30-08:00 London, signals by 09:00, flat 16:30)
- P5 BTC TKY, P6 ETH TKY (box 08:30-09:00 Tokyo, signals by 10:00, flat 15:00)

## Bar (per hypothesis)
PASS iff mean R >= +0.10 AND bootstrap P(mean <= 0) <= 0.01 AND years with mean R > 0 >= 5 of 7.
AND a split check: mean R > 0 in BOTH 2020-2022 and 2023-2026.
Anything else = NOT SHOWN, not used in any plan or bot. No parameter changes after seeing results.
Secondary (descriptive): wins, trades a year, daily-R correlation with the NQ NY stream.
Script: futures/perps/perps_box.py, output PERPS_BOX_OUTPUT.txt. Data stays outside the repo (scratchpad).
