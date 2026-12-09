"""Symbols, costs, sessions and splits, exactly as fixed in docs/PLAN.md."""
SYMBOLS = {
    # name: (source, file stem, cost, cost_is_pct)
    "NQ": ("cme", "futures_NQ.F_1m", 1.0, False),
    "ES": ("cme", "futures_ES.F_1m", 0.75, False),
    "GC": ("cme", "futures_GC.F_1m", 0.32, False),
    "SI": ("cme", "futures_SI.F_1m", 0.008, False),
    "BTC": ("binance", "BTCUSDT", 0.0015, True),
    "ETH": ("binance", "ETHUSDT", 0.0015, True),
}
SESSIONS = {  # name: (time zone, open minute of day, flat minute of day)
    "TKY": ("Asia/Tokyo", 540, 900),
    "LDN": ("Europe/London", 480, 990),
    "NY": ("America/New_York", 570, 960),
}
DEV_END = "2022-12-31"
TEST_SPLIT = "2025-01-01"  # TEST halves: 2023-24 / 2025-26
