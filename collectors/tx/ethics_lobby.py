"""Who is registered to lobby the Texas Legislature, from the Texas Ethics Commission.

The Commission publishes, for each year, a workbook of registered lobbyists grouped by client,
"updated daily for the current year". On the owner's word, December 1, 2026, the radar reads
this year's workbook and last year's once a day, with conditional requests, so an unchanged
file costs nothing. See docs/sources/tx_ethics_lobby.md.

The workbook names lobbyists, with their addresses and phone numbers. Lobbyists are private
people. The owner decided on December 1, 2026 that the archive keeps the whole file: the
source is marked personal_rows, so an administrator reads the stored file and a reviewer does
not. The site shows only client names, start dates and how many registrations each has.

In the experiment of December 1, 2026, registrations by data center, compute and large-load
power companies went from 30 in 2024 to 92 in 2026. A registration says a company is spending
money at the Capitol. It never says where. See docs/experiments/2026-12-01-lobbying.md.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re

from collectors.base import Collector, FetchResult, LayoutChanged
from collectors.xlsx import sheet_names, sheet_rows

BASE = "https://www.ethics.texas.gov/data/search/lobby"
COLUMNS = (
    "Client Name", "FilerID", "Lobby Name", "Lobby Addr 1", "Lobby Addr 2", "City", "State",
    "Zip", "Phone Number", "Start", "Stop", "Method Payment", "Amount",
)  # fmt: skip
_DATE = re.compile(r"(\d{2})/(\d{2})/(\d{4})")


def list_url(year: int) -> str:
    return f"{BASE}/{year}/{year}LobbyGroupByClient.xlsx"


def year_of(url: str) -> int:
    return int(url.rsplit("/", 2)[-2])


def _date(text: str, what: str) -> str | None:
    if not text.strip():
        return None
    m = _DATE.fullmatch(text.strip())
    if not m:
        raise LayoutChanged(f"{what} is not a date: {text!r}")
    month, day, year = m.groups()
    return dt.date(int(year), int(month), int(day)).isoformat()


def parse(body: bytes) -> list[dict]:
    """One row per registration: the client, start and stop. Nothing about the lobbyist.

    The lobbyist's name, address and phone are read past and never returned.
    """
    names = sheet_names(body)
    if not names:
        raise LayoutChanged("the workbook has no sheet")
    rows = sheet_rows(body, names[0])
    header = tuple(next(rows, []))
    if header[: len(COLUMNS)] != COLUMNS:
        raise LayoutChanged(f"the client list's columns have changed: {header}")
    out = []
    for row in rows:
        if not any(row):
            continue
        row = row + [""] * (len(COLUMNS) - len(row))
        client = " ".join(row[0].split())
        if not client and not row[9].strip():
            continue  # the list ends with lobbyists who registered with no client yet
        if not client:
            raise LayoutChanged("a registration has a start date and no client")
        out.append(
            {
                "client": client,
                "start": _date(row[9], "a start date"),
                "stop": _date(row[10], "a stop date"),
            }
        )
    if not out:
        raise LayoutChanged("the client list is empty")
    return out


class EthicsLobby(Collector):
    source_id = "tx_ethics_lobby"

    def __init__(self, today: dt.date | None = None) -> None:
        self.today = today or dt.datetime.now(dt.UTC).date()

    def urls(self) -> list[str]:
        return [list_url(self.today.year), list_url(self.today.year - 1)]

    def content_key(self, result: FetchResult) -> str:
        """Changes only when a client, start or stop changes. Raises LayoutChanged."""
        kept = sorted(parse(result.body), key=lambda r: (r["client"], r["start"] or ""))
        return hashlib.sha256(json.dumps(kept).encode()).hexdigest()
