"""Texas JETI (Chapter 403) applications and agreements, from the Comptroller's main host.

JETI limits a project's school district taxable value for ten years. The Comptroller posts
each application, its documents and its agreement. On the owner's word, December 1, 2026, the
radar reads two kinds of page, both on comptroller.texas.gov, which robots allows:

- the current agreements page, one row per executed agreement with the project type, proposed
  investment, limitation percentage and minimum jobs, and
- each application's detail page, which names the school district and applicant and lists
  every posted document with its date. The pages are walked by number from J0001 until five
  numbers in a row hold no application.

The application list's data service on api.comptroller.texas.gov and the documents on
assets.comptroller.texas.gov are never fetched. Both hosts answer 403 to robots. See
docs/sources/tx_comptroller_jeti.md.

No applicant had been a data center on December 1, 2026. The radar shows the applications as
context: what Texas is giving up in taxes, and where new power plants are applying.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
from collections.abc import Iterable

from selectolax.lexbor import LexborHTMLParser as HTMLParser

from collectors.base import Collector, FetchResult, LayoutChanged

HOST = "https://comptroller.texas.gov"
AGREEMENTS = f"{HOST}/economy/development/prop-tax/jeti/current-agreements.php"
DETAIL = f"{HOST}/economy/development/prop-tax/jeti/application-details.php?id="
DOCUMENTS = "https://assets.comptroller.texas.gov/open-data/jeti/"
EMPTY_RUN = 5  # gaps of two empty numbers occur, so stop only after five

_NUMBER = re.compile(r"J\d{4}")
_POSTED = re.compile(r"Posted (\d{2})/(\d{2})/(\d{4})")
AGREEMENT_COLUMNS = (
    "Application #",
    "Applicant",
    "School District",
    "Project Type",
    "Proposed Investment",
    "Limitation Percentage",
    "Minimum Required Jobs",
)


def detail_url(number: int) -> str:
    return f"{DETAIL}J{number:04d}"


def _clean(text: str) -> str:
    return " ".join(html.unescape(text).split())


def _content(body: bytes, heading: str) -> HTMLParser:
    tree = HTMLParser(body.decode("utf-8", errors="replace"))
    h1 = tree.css_first("h1")
    if h1 is None or heading not in _clean(h1.text()):
        raise LayoutChanged(f"not the JETI page the radar expects: no heading {heading!r}")
    return tree


def parse_detail(body: bytes) -> dict | None:
    """One application: its number, district, applicant and posted documents. None if empty."""
    tree = _content(body, "Application Details")
    main = next((d for d in tree.css("div.medium-8") if d.css_first("h2")), None)
    heading = main.css_first("h2") if main else None
    if main is None or heading is None:
        raise LayoutChanged("the detail page has no application heading")
    title = _clean(heading.text())
    if title.replace(",", "").strip() == "":
        return None  # a number with no application
    parts = [p.strip() for p in title.split(",", 2)]
    if len(parts) != 3 or not _NUMBER.fullmatch(parts[0]) or not parts[1] or not parts[2]:
        raise LayoutChanged(f"the application heading has changed: {title!r}")
    number, district, applicant = parts

    documents: list[dict] = []
    phase = None
    for node in main.iter():
        if node.tag == "h3":
            phase = _clean(node.text())
        elif node.tag == "a" and phase is not None:
            link = node.attributes.get("href") or ""
            if not link.startswith(DOCUMENTS):
                continue
            after = node.next
            tail = after.text() if after is not None and after.tag == "-text" else ""
            when = _POSTED.search(tail or "")
            if when is None:
                raise LayoutChanged(f"a document on {number} has no posted date")
            month, day, year = when.groups()
            documents.append(
                {
                    "phase": phase,
                    "name": _clean(node.text()),
                    "posted": dt.date(int(year), int(month), int(day)).isoformat(),
                    "url": link,
                }
            )
    if not documents:
        raise LayoutChanged(f"{number} names an applicant but lists no documents")
    return {"number": number, "district": district, "applicant": applicant, "documents": documents}


def parse_agreements(body: bytes) -> list[dict]:
    """The current agreements table, one row per agreement, as written on the page."""
    tree = _content(body, "Current Agreements")
    table = tree.css_first("div.medium-8 table")
    if table is None:
        raise LayoutChanged("the agreements page has no table")
    header = tuple(_clean(th.text()) for th in table.css('thead th[scope="col"]'))
    if header != AGREEMENT_COLUMNS:
        raise LayoutChanged(f"the agreements table's columns have changed: {header}")
    rows: list[dict] = []
    for tr in table.css("tbody tr"):
        first = tr.css_first('th[scope="row"]')
        cells = [_clean(first.text()) if first else ""] + [_clean(td.text()) for td in tr.css("td")]
        if len(cells) != len(AGREEMENT_COLUMNS) or not _NUMBER.fullmatch(cells[0]):
            raise LayoutChanged(f"an agreement row has changed: {cells}")
        rows.append(
            {
                "number": cells[0],
                "applicant": cells[1],
                "district": cells[2],
                "project_type": cells[3],
                "investment": cells[4],
                "limitation": cells[5],
                "jobs": cells[6].rstrip(" *").strip(),
            }
        )
    if not rows:
        raise LayoutChanged("the agreements table is empty")
    return rows


_AMOUNT = re.compile(r"\$\s*([\d.,]+)\s*(billion|million|thousand)?", re.IGNORECASE)
_SCALE = {"billion": 1e9, "million": 1e6, "thousand": 1e3, None: 1.0}


def investment_dollars(text: str) -> float | None:
    """ "$1.7 billion" as 1.7e9, for sorting only. The page's own words are what is shown."""
    m = _AMOUNT.search(text or "")
    if not m:
        return None
    try:
        value = float(m.group(1).replace(",", ""))
    except ValueError:
        return None
    return value * _SCALE[(m.group(2) or "").lower() or None]


class ComptrollerJeti(Collector):
    source_id = "tx_comptroller_jeti"
    max_urls = 400
    conditional_requests = False  # every page must be read to find the next number

    def __init__(self) -> None:
        self._empty = 0

    def urls(self) -> list[str]:
        self._empty = 0
        return [AGREEMENTS, detail_url(1)]

    def follow(self, result: FetchResult) -> Iterable[str]:
        """The next number, until five in a row hold no application."""
        if not result.url.startswith(DETAIL):
            return ()
        number = int(result.url.rsplit("J", 1)[-1])
        self._empty = 0 if parse_detail(result.body) is not None else self._empty + 1
        return () if self._empty >= EMPTY_RUN else (detail_url(number + 1),)

    def content_key(self, result: FetchResult) -> str:
        """Changes only when the application or the table changes. Raises LayoutChanged."""
        kept = (
            parse_agreements(result.body) if result.url == AGREEMENTS else parse_detail(result.body)
        )
        return hashlib.sha256(json.dumps(kept, sort_keys=True).encode()).hexdigest()
