"""The Public Utility Commission of Texas' daily filing lists, and the docket searches they lead to.

The commission's agency counsel said on November 30, 2026 that public filings are for public
use, and asked that downloads be throttled. See docs/sources/tx_puc_interchange.md.

A run reads two kinds of page, both plain HTML that needs no script:

- **The daily list of electric filings**, one page a day, for the last week. Each row gives the
  docket's control number, the item, its type, the date, the filer and a description. Filers
  are often members of the public, so the page is not kept. It is reduced to the rows whose
  description holds a term, without the filer.
- **A docket search** for each term found on a day. It asks for the dockets that had a filing
  that day whose description holds the term, and answers with each docket's utility and its
  case style. The case style names the place: "... IN BELL, BURNET AND MILAM COUNTIES".

No filing is downloaded. A docket's own page can list thousands of filings and is not read.
"""

from __future__ import annotations

import datetime as dt
import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from typing import ClassVar
from zoneinfo import ZoneInfo

import httpx
from selectolax.lexbor import LexborHTMLParser

from collectors.base import Collector, FetchResult, LayoutChanged, Reduced

HOST = "https://interchange.puc.texas.gov"
DAILY = f"{HOST}/search/dailyfilings/"
DOCKETS = f"{HOST}/search/dockets/"
CENTRAL = ZoneInfo("America/Chicago")

# What a filing's description must hold for its docket to be searched. Each pattern is searched
# for with the words on the right, which the commission's search matches anywhere in a
# description, so "data centers" is found by "data center".
TERMS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bdata\s+cent(?:er|re)s?\b", re.I), "data center"),
    (re.compile(r"\bdatacent(?:er|re)s?\b", re.I), "datacenter"),
    (re.compile(r"\blarge\s+loads?\b", re.I), "large load"),
)

# Water and sewer filings, on the owner's word of December 1, 2026: a landowner asking to leave
# a water utility's area. A developer files once it controls the land and before it builds.
# Most are homebuilders. See docs/experiments/2026-12-01-land-and-water.md.
WATER_TERMS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bexpedited\s+release\b", re.I), "expedited release"),
    (re.compile(r"\bdecertif", re.I), "decertif"),
)

_DAILY_COLUMNS = (
    "Control Number",
    "Item Number",
    "Item Type",
    "Date Filed",
    "Utility Type",
    "Filing Party",
    "Filing Description",
)
_DOCKET_COLUMNS = ("Control", "Filings", "Utility", "Description (Case Style)")
# A docket search says "7 record(s) found." A daily list says "106 filing(s)".
_FOUND = re.compile(r"(\d+)\s*(?:record\(s\) found|filing\(s\))")
# The pager's "next" item, when it is not greyed out. Every page saved so far fits on one.
_NEXT_OPEN = re.compile(r'<li class="(?![^"]*disabled)[^"]*PagedList-skipToNext')


@dataclass(frozen=True)
class Filing:
    control: str
    item: str
    item_type: str
    filed: dt.date
    utility_type: str
    description: str  # the filer is not kept


@dataclass(frozen=True)
class Docket:
    control: str
    filings: int  # filings that matched the search
    utility: str
    case_style: str


def daily_url(day: dt.date, utility: str = "E") -> str:
    """One day's filing list: E for electric, W for water and sewer."""
    iso = day.isoformat()
    return f"{DAILY}?DateFiledFrom={iso}&DateFiledTo={iso}&UtilityType={utility}"


def is_water(url: str) -> bool:
    return httpx.URL(url).params.get("UtilityType") == "W"


def docket_search_url(day: dt.date, term: str, utility: str = "A") -> str:
    """The dockets that had a filing on this day whose description holds the term."""
    stamp = f"{day:%m/%d/%Y} 00:00:00"
    params = {
        "UtilityType": utility,
        "ItemMatch": "0",
        "DateFiledFrom": stamp,
        "DateFiledTo": stamp,
        "FilingDescription": term,
        "SortOrder": "Ascending",
    }
    return str(httpx.URL(DOCKETS, params=params))


def docket_page(control: str) -> str:
    """The docket's own page, for a person to read. The collector never fetches it."""
    return f"{HOST}/search/filings/?ControlNumber={control}"


_IN_COUNTY = re.compile(r"\bIN\s+([A-Z][A-Z .'&-]*?\s+COUNT(?:Y|IES))\b", re.I)


def county_phrase(case_style: str) -> str | None:
    """The last "in ... County" phrase of a case style: "IN HAYS AND TRAVIS COUNTIES"."""
    found = _IN_COUNTY.findall(case_style)
    return found[-1] if found else None


def terms_in(text: str, water: bool = False) -> list[str]:
    return [term for pattern, term in (WATER_TERMS if water else TERMS) if pattern.search(text)]


def _cell(node) -> str:
    return " ".join(node.text(separator=" ").split())


def _table(body: bytes, columns: tuple[str, ...]):
    tree = LexborHTMLParser(body.decode("utf-8", "replace"))
    found = _FOUND.search(tree.body.text() if tree.body else "")
    if not found:
        raise LayoutChanged("no line that says how many were found")
    count = int(found.group(1))
    if count == 0:
        return count, []
    table = tree.css_first("table")
    if table is None:
        raise LayoutChanged("no results table")
    header = [_cell(th) for th in table.css("th")]
    if [
        h.replace("▲", "")
        .replace("▼", "")
        .replace("sorted ascending", "")
        .replace("sorted descending", "")
        .strip()
        for h in header
    ] != list(columns):
        raise LayoutChanged(f"columns changed: {header}")
    rows = []
    for tr in table.css("tr"):
        cells = tr.css("td")
        if "pagination" in (tr.html or "") or "Export to Excel" in tr.text():
            continue  # the pager and export row
        if not cells:
            continue
        if len(cells) != len(columns):
            raise LayoutChanged(f"a row has {len(cells)} cells, not {len(columns)}")
        rows.append([_cell(td) for td in cells])
    if _NEXT_OPEN.search(table.html or ""):
        raise LayoutChanged("results run to a second page")
    return count, rows


def parse_daily(body: bytes) -> list[Filing]:
    count, rows = _table(body, _DAILY_COLUMNS)
    if len(rows) != count:
        raise LayoutChanged(f"{count} filings listed but {len(rows)} rows read")
    out = []
    for control, item, item_type, filed, utility_type, _filer, description in rows:
        try:
            day = dt.datetime.strptime(filed, "%m/%d/%Y").date()
        except ValueError as exc:
            raise LayoutChanged(f"unreadable date {filed!r}") from exc
        out.append(Filing(control, item, item_type, day, utility_type, description))
    return out


def parse_dockets(body: bytes) -> list[Docket]:
    count, rows = _table(body, _DOCKET_COLUMNS)
    out = [Docket(c, int(n), utility, style) for c, n, utility, style in rows]
    if len(out) != count:
        raise LayoutChanged(f"{count} records found but {len(out)} rows read")
    return out


def search_of(url: str) -> tuple[dt.date, str] | None:
    """The day and term of a docket search address, or None for another page."""
    parsed = httpx.URL(url)
    if not url.startswith(DOCKETS):
        return None
    try:
        day = dt.datetime.strptime(parsed.params["DateFiledFrom"][:10], "%m/%d/%Y").date()
    except (KeyError, ValueError):
        return None
    return day, parsed.params.get("FilingDescription", "")


class PucInterchange(Collector):
    """The last week of daily electric and water filing lists, then a docket search for each
    term found."""

    source_id = "tx_puc_interchange"
    back_days: ClassVar[int] = 7
    max_urls = 60

    def __init__(self, today: dt.date | None = None, back_days: int | None = None) -> None:
        self.today = today or dt.datetime.now(CENTRAL).date()
        if back_days is not None:
            self.back_days = back_days

    def urls(self) -> Iterable[str]:
        days = [self.today - dt.timedelta(days=n) for n in range(self.back_days)]
        return [daily_url(d) for d in days] + [daily_url(d, "W") for d in days]

    def _matches(self, result: FetchResult) -> list[Filing] | None:
        if not result.url.startswith(DAILY):
            return None
        water = is_water(result.url)
        return [f for f in parse_daily(result.body) if terms_in(f.description, water)]

    def follow(self, result: FetchResult) -> Iterable[str]:
        hits = self._matches(result)
        if not hits:
            return []
        water = is_water(result.url)
        out: list[str] = []
        for filing in hits:
            for term in terms_in(filing.description, water):
                url = docket_search_url(filing.filed, term, "W" if water else "A")
                if url not in out:
                    out.append(url)
        return out

    def reduce(self, result: FetchResult) -> Reduced | None:
        """A daily list is kept as its matching rows, without the filer. A docket search is
        kept as it is: it names the utility and the case style, not who filed."""
        if not result.url.startswith(DAILY):
            return None
        rows = parse_daily(result.body)
        water = is_water(result.url)
        day = httpx.URL(result.url).params["DateFiledFrom"]
        kept = {
            "date": day,
            "rows_read": len(rows),
            "rows": [
                {
                    "control": f.control,
                    "item": f.item,
                    "item_type": f.item_type,
                    "filed": f.filed.isoformat(),
                    "description": f.description,
                    "terms": terms_in(f.description, water),
                }
                for f in rows
                if terms_in(f.description, water)
            ],
        }
        body = json.dumps(kept, indent=1, ensure_ascii=False).encode()
        return Reduced(body=body, content_type="application/json", meta={"rows_read": len(rows)})
