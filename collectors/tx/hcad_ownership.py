"""Recent land purchases by companies in Harris County, from the appraisal district's weekly file.

The Harris Central Appraisal District publishes the ownership history of every account as one
zip, about 31 MB, rebuilt weekly. It holds an account number, purchase date, owner name and
site address for 1.6 million accounts, most of them homes owned by people.

On the owner's word, December 1, 2026, the radar reads it weekly with a conditional request.
The file is not kept. Each run stores, in its place, the rows bought in the last 180 days by
an owner whose name shows a company, by the radar's own rule in pipeline/entities.py. Every
other name is dropped before anything is stored. See docs/sources/tx_appraisal_districts.md.

In the experiment of December 1, 2026, EdgeConnex Operations 5D LLC appeared with a purchase on
July 16, 2026, and was not on the Comptroller's list. See
docs/experiments/2026-12-01-land-and-water.md. A purchase is never by itself a data center.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import zipfile

from collectors.base import Collector, FetchResult, LayoutChanged, Reduced
from pipeline.entities import classify_party

BASE = "https://download.hcad.org/data/CAMA"
TABLE = "ownership_history.txt"
COLUMNS = ["acct", "purchase_date", "name", "site_address"]
WINDOW_DAYS = 180
ACCOUNT_PAGE = "https://hcad.org/property-search/real-property/real-property-details/"


def file_url(year: int) -> str:
    return f"{BASE}/{year}/Real_acct_ownership_history.zip"


def _date(text: str) -> dt.date | None:
    try:
        return dt.datetime.strptime(text.strip(), "%m/%d/%Y").date()
    except ValueError:
        return None


def read_file(body: bytes, today: dt.date, min_rows: int = 100_000) -> dict:
    """Recent purchases by companies, from the zipped table. Raises LayoutChanged."""
    try:
        archive = zipfile.ZipFile(io.BytesIO(body))
        handle = archive.open(TABLE)
    except (zipfile.BadZipFile, KeyError) as exc:
        raise LayoutChanged(f"the ownership file could not be read: {exc}") from exc
    since = today - dt.timedelta(days=WINDOW_DAYS)
    lines = io.TextIOWrapper(handle, encoding="latin-1", newline="")
    header = [c.strip().lower() for c in next(lines).rstrip("\r\n").split("\t")]
    if header != COLUMNS:
        raise LayoutChanged(f"the ownership table's columns have changed: {header}")
    rows, seen, newest = [], 0, None
    for line in lines:
        cells = line.rstrip("\r\n").split("\t")
        if len(cells) != len(COLUMNS):
            continue
        seen += 1
        bought = _date(cells[1])
        if bought is None or bought > today:
            continue
        newest = bought if newest is None or bought > newest else newest
        if bought < since:
            continue
        name = " ".join(cells[2].split())
        if classify_party(name).kind != "company":
            continue  # a person, a trust or an unclear name: never stored
        rows.append(
            {
                "account": cells[0].strip(),
                "purchase_date": bought.isoformat(),
                "owner": name,
                "site_address": " ".join(cells[3].split()) or None,
            }
        )
    if seen < min_rows:
        raise LayoutChanged(f"the ownership table has only {seen} rows")
    rows.sort(key=lambda r: (r["purchase_date"], r["account"]))
    return {
        "rows_read": seen,
        "newest_purchase": newest.isoformat() if newest else None,
        "window_days": WINDOW_DAYS,
        "purchases": rows,
    }


class HcadOwnership(Collector):
    source_id = "tx_hcad_ownership"

    def __init__(self, today: dt.date | None = None, min_rows: int = 100_000) -> None:
        self.today = today or dt.datetime.now(dt.UTC).date()
        self.min_rows = min_rows  # a smaller table means the file is broken, not quiet

    def urls(self) -> list[str]:
        return [file_url(self.today.year)]

    def reduce(self, result: FetchResult) -> Reduced:
        kept = read_file(result.body, self.today, self.min_rows)
        return Reduced(
            body=json.dumps(kept, sort_keys=True, separators=(",", ":")).encode(),
            content_type="application/json",
            meta={"purchases": len(kept["purchases"]), "rows_read": kept["rows_read"]},
        )
