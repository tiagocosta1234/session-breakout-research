"""Session clocks. Each session is defined in its own exchange's time zone, so daylight-saving
changes in the US, UK, Germany and Japan are handled by the time-zone database, not by hand."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Session:
    name: str
    tz: str
    open: str   # "HH:MM" local
    close: str  # "HH:MM" local


SESSIONS = {
    "asia": Session("asia", "Asia/Tokyo", "09:00", "15:00"),
    "london": Session("london", "Europe/London", "08:00", "16:30"),
    "frankfurt": Session("frankfurt", "Europe/Berlin", "09:00", "17:30"),
    "newyork": Session("newyork", "America/New_York", "09:30", "16:00"),
}

# market -> sessions tested on it (see docs/PLAN.md)
PAIRS = [("NQ", "newyork"), ("ES", "newyork"), ("DAX", "frankfurt"),
         ("GC", "asia"), ("GC", "london"), ("GC", "newyork")]


def session_days(bars: pd.DataFrame, s: Session):
    """Yield (local date, bars of that session in local time) for every day with data at the open."""
    local = bars.tz_convert(s.tz)
    for day, g in local.groupby(local.index.date):
        g = g.between_time(s.open, s.close, inclusive="left")
        if len(g) and g.index[0].strftime("%H:%M") == s.open:
            yield day, g
