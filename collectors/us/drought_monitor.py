"""Drought by county in Texas and Michigan, from the U.S. Drought Monitor's statistics service.

The Drought Monitor maps drought every week, dated Tuesday and released Thursday. Its
statistics service gives, for each county, the share of the county's area in each class:
None, D0 (abnormally dry), D1 (moderate), D2 (severe), D3 (extreme) and D4 (exceptional).
The classes are cumulative: D1 includes D2 to D4. On the owner's word, December 1, 2026, the
radar asks once a week for the past two weeks, one call for Texas and one for Michigan. See
docs/sources/us_drought_monitor.md.

The map's shape files sit under droughtmonitor.unl.edu/data/, which robots closes to scripts.
They are never fetched. The service host publishes no robots file.

Credit, in the Drought Monitor's words: "Data courtesy of NDMC". Drought is context for water.
It is not a sign of a data center.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
from urllib.parse import parse_qs, urlsplit

from collectors.base import Collector, FetchResult, LayoutChanged

BASE = (
    "https://usdmdataservices.unl.edu/api/CountyStatistics/"
    "GetDroughtSeverityStatisticsByAreaPercent"
)
STATES = ("TX", "MI")
STATE_CODES = {"TX": "48", "MI": "26"}
COLUMNS = [
    "MapDate", "FIPS", "County", "State", "None", "D0", "D1", "D2", "D3", "D4",
    "ValidStart", "ValidEnd", "StatisticFormatID",
]  # fmt: skip
CLASSES = ("none", "d0", "d1", "d2", "d3", "d4")


def stats_url(state: str, today: dt.date) -> str:
    start = today - dt.timedelta(days=13)
    fmt = "{d.month}/{d.day}/{d.year}"
    return (
        f"{BASE}?aoi={state}&startdate={fmt.format(d=start)}"
        f"&enddate={fmt.format(d=today)}&statisticsType=1"
    )


def _share(text: str, what: str) -> float:
    try:
        value = float(text)
    except ValueError as exc:
        raise LayoutChanged(f"{what} is not a number: {text!r}") from exc
    if not 0 <= value <= 100:
        raise LayoutChanged(f"{what} is not a share of 100: {value}")
    return value


def parse(body: bytes, state: str) -> dict:
    """The newest week in the table: its dates and each county's share in each class."""
    reader = csv.reader(io.StringIO(body.decode("utf-8-sig", errors="replace")))
    header = next(reader, None)
    if header != COLUMNS:
        raise LayoutChanged(f"the drought table's columns have changed: {header}")
    weeks: dict[str, list[list[str]]] = {}
    for row in reader:
        if not row:
            continue
        if len(row) != len(COLUMNS):
            raise LayoutChanged(f"a drought row has {len(row)} fields")
        if row[3] != state or not row[1].startswith(STATE_CODES[state]) or len(row[1]) != 5:
            raise LayoutChanged(f"asked for {state}, the table gives {row[3]} {row[1]}")
        if row[12] != "1":
            raise LayoutChanged("the table is not in cumulative percent of area")
        weeks.setdefault(row[0], []).append(row)
    if not weeks:
        raise LayoutChanged(f"the drought table for {state} is empty")
    newest = max(weeks)
    rows = weeks[newest]
    counties = []
    for row in rows:
        shares = {c: _share(row[4 + i], f"{row[2]} {c}") for i, c in enumerate(CLASSES)}
        counties.append({"fips": row[1], **shares})
    counties.sort(key=lambda c: c["fips"])
    return {
        "state": state,
        "map_date": dt.datetime.strptime(newest, "%Y%m%d").date().isoformat(),
        "valid_start": rows[0][10],
        "valid_end": rows[0][11],
        "counties": counties,
    }


def worst_class(county: dict) -> str | None:
    """The worst class covering at least half the county, or None below D0."""
    for c in ("d4", "d3", "d2", "d1", "d0"):
        if county[c] >= 50:
            return c.upper()
    return None


class DroughtMonitor(Collector):
    source_id = "us_drought_monitor"

    def __init__(self, today: dt.date | None = None) -> None:
        self.today = today or dt.datetime.now(dt.UTC).date()

    def urls(self) -> list[str]:
        return [stats_url(s, self.today) for s in STATES]

    def content_key(self, result: FetchResult) -> str:
        """The same week's figures read again are not a new copy. Raises LayoutChanged."""
        state = parse_qs(urlsplit(result.url).query)["aoi"][0]
        kept = parse(result.body, state)
        return hashlib.sha256(json.dumps(kept, sort_keys=True).encode()).hexdigest()
