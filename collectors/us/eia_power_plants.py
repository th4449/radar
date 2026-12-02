"""Power plants in Texas and Michigan, from EIA's monthly generator inventory (Form EIA-860M).

EIA publishes one workbook a month, about 14 MB, with a row for every generator of 1 MW or more
in the country. On the owner's word, December 1, 2026, the radar reads the EIA-860M page, takes
the newest month it links and downloads that workbook. See docs/sources/us_eia_power_plants.md.

The workbook is not kept. Each run stores, in its place, the operating and planned plants in
Texas and Michigan, one row per plant and status, with the workbook's address, size and hash.
A plant with operating units and planned ones appears once for each.

The page's links run ahead of the files: links for the two newest months sit inside an HTML
comment and lead nowhere. Comments are removed before the links are read.

EIA data is public domain. Credit: "Source: U.S. Energy Information Administration, Form
EIA-860M." Power plants are context for the map. A plant is not a sign of a data center.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from urllib.parse import urljoin

from collectors.base import Collector, FetchResult, LayoutChanged, Reduced
from collectors.xlsx import sheet_rows

PAGE = "https://www.eia.gov/electricity/data/eia860m/"
STATES = ("TX", "MI")
MONTHS = (
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
)  # fmt: skip
_FILE = re.compile(
    r'href="(/electricity/data/eia860m/(?:archive/)?xls/([a-z]+)_generator(\d{4})\.xlsx)"'
)
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_TITLE = re.compile(r"Inventory of (Operating|Planned) Generators as of ([A-Z][a-z]+ \d{4})")

# Columns the radar reads, by sheet. A sheet without one of them stops the run.
COMMON = (
    "Entity Name", "Plant ID", "Plant Name", "Plant State", "County",
    "Nameplate Capacity (MW)", "Technology", "Status", "Latitude", "Longitude",
)  # fmt: skip
PLANNED_ONLY = ("Planned Operation Year",)

# The planned sheet's status codes, in the words the site uses.
STAGES = {
    "P": "not started",
    "L": "awaiting approvals",
    "T": "approved, not under way",
    "U": "under construction",
    "V": "under construction",
    "TS": "built, not yet running",
    "OT": "other",
}


def newest_file(body: bytes) -> str:
    """The address of the newest workbook the page really links."""
    text = _COMMENT.sub("", body.decode("utf-8", errors="replace"))
    found = [
        (int(year), MONTHS.index(month), path)
        for path, month, year in _FILE.findall(text)
        if month in MONTHS
    ]
    if not found:
        raise LayoutChanged("the EIA-860M page links no monthly workbook")
    return urljoin(PAGE, max(found)[2])


def _number(text: str, what: str) -> float | None:
    text = text.strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError as exc:
        raise LayoutChanged(f"{what} is not a number: {text!r}") from exc


def _sheet(body: bytes, name: str) -> tuple[str, list[dict]]:
    rows = sheet_rows(body, name)
    title = ""
    header: list[str] | None = None
    out: list[dict] = []
    for row in rows:
        if header is None:
            if row and row[0].startswith("Inventory of"):
                title = row[0]
            if "Plant ID" in row:
                header = row
                need = COMMON + (PLANNED_ONLY if name == "Planned" else ())
                missing = [c for c in need if c not in header]
                if missing:
                    raise LayoutChanged(f"sheet {name} has no column {missing}")
            continue
        # A workbook leaves empty cells at the end of a row out. Pad the row, or a plant with
        # no coordinates would stop the whole run in place of being skipped.
        cells = dict(zip(header, list(row) + [""] * (len(header) - len(row)), strict=False))
        if cells.get("Plant State") in STATES:
            out.append(cells)
    if header is None:
        raise LayoutChanged(f"sheet {name} has no header row")
    return title, out


def read_workbook(body: bytes, url: str) -> dict:
    """The operating and planned plants in Texas and Michigan, one row per plant and status."""
    plants: dict[tuple[int, str], dict] = {}
    month = None
    for sheet, status in (("Operating", "operating"), ("Planned", "planned")):
        title, rows = _sheet(body, sheet)
        m = _TITLE.search(title)
        if not m:
            raise LayoutChanged(f"sheet {sheet} has no title naming its month: {title!r}")
        if month not in (None, m.group(2)):
            raise LayoutChanged("the sheets name different months")
        month = m.group(2)
        for cells in rows:
            pid = int(_number(cells["Plant ID"], "Plant ID") or 0)
            mw = _number(cells["Nameplate Capacity (MW)"], "capacity") or 0.0
            lat = _number(cells["Latitude"], "latitude")
            lon = _number(cells["Longitude"], "longitude")
            if not pid or lat is None or lon is None:
                continue
            plant = plants.setdefault(
                (pid, status),
                {
                    "plant_id": pid,
                    "name": cells["Plant Name"],
                    "owner": cells["Entity Name"],
                    "state": cells["Plant State"],
                    "county": cells["County"],
                    "status": status,
                    "mw": 0.0,
                    "lat": round(lat, 4),
                    "lon": round(lon, 4),
                    "by_tech": {},
                    "stages": set(),
                    "year": None,
                },
            )
            plant["mw"] += mw
            tech = cells["Technology"] or "Other"
            plant["by_tech"][tech] = plant["by_tech"].get(tech, 0.0) + mw
            if status == "planned":
                code = re.match(r"\((\w+)\)", cells["Status"] or "")
                plant["stages"].add(STAGES.get(code.group(1), "planned") if code else "planned")
                year = _number(cells["Planned Operation Year"], "planned year")
                if year and (plant["year"] is None or year < plant["year"]):
                    plant["year"] = int(year)
    out = []
    for p in plants.values():
        by_tech = p.pop("by_tech")
        p["technology"] = max(by_tech, key=lambda t: (by_tech[t], t))
        p["mw"] = round(p["mw"], 1)
        stages = sorted(p.pop("stages"))
        if p["status"] == "planned":
            p["stage"] = stages[0] if len(stages) == 1 else "mixed"
        else:
            p.pop("year")
        out.append(p)
    out.sort(key=lambda p: (p["state"], -p["mw"], p["plant_id"], p["status"]))
    if not any(p["state"] == "TX" for p in out) or not any(p["state"] == "MI" for p in out):
        raise LayoutChanged("the workbook gave no plants for Texas or for Michigan")
    return {"data_month": month, "workbook": url, "plants": out}


class EiaPowerPlants(Collector):
    source_id = "us_eia_power_plants"

    def urls(self) -> list[str]:
        return [PAGE]

    def follow(self, result: FetchResult) -> Iterable[str]:
        return (newest_file(result.body),) if result.url == PAGE else ()

    def content_key(self, result: FetchResult) -> str | None:
        """The page is stored again only when its newest workbook changes."""
        return newest_file(result.body) if result.url == PAGE else None

    def reduce(self, result: FetchResult) -> Reduced | None:
        if result.url == PAGE:
            return None
        kept = read_workbook(result.body, result.url)
        return Reduced(
            body=json.dumps(kept, sort_keys=True, separators=(",", ":")).encode(),
            content_type="application/json",
            meta={"data_month": kept["data_month"], "plants": len(kept["plants"])},
        )
