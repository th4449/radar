"""Prince William County pending planning cases, marked where the County's own data center
campus list names them.

Prince William County, Virginia publishes two layers on its GIS host, gisweb.pwcva.gov:

- Data Center Campuses: the County's own list of data center campuses, planned, pending and
  completed, each with its zoning case number. Five County offices compile it.
- Planning Pending Cases: every rezoning, proffer amendment and special use permit before the
  County, with the date it was sent on and a link to the staff report.

A pending case rarely says "data center" in its name. Of 13 pending cases on the campus list on
November 2, 2026, three did. So each run reads the campus list first, then the pending cases,
and stores the pending cases with the campus the County ties each one to. The campus list is
stored as it came. The pending cases are stored as that marked extract, with the address, size
and hash of the County's answer.

Each pending case comes with the boundary the County draws for it. One point is kept from it,
the center of its largest part, so a site can be shown where the County's map shows the case.
The boundary itself is not stored. The campus list is asked for no boundaries. See
collectors/arcgis.py.

The host publishes no robots file. The County's GIS Data Portal terms disclaim liability and
ask the user to indemnify the County. The owner accepted them on December 4, 2026, and the
source is read weekly since. See docs/sources/va_pwc_applications.md.

Case names are the County's. Some are named for a property. A reviewer reads the County's
record before anything is said about a case.
"""

from __future__ import annotations

import hashlib
import json

from collectors.arcgis import day, query_url, rows, set_aside_stand_ins, text
from collectors.base import Collector, FetchResult, LayoutChanged, Reduced

HOST = "https://gisweb.pwcva.gov/arcgis/rest/services"
CAMPUSES = f"{HOST}/CountyMapper/LandDevelopment/MapServer/11"
PENDING = f"{HOST}/Planning/Land_Development/MapServer/4"
COUNTY_FIPS = "51153"
# West, south, east, north. A point outside it is not kept. The County's outline runs from
# -77.716 to -77.221 and from 38.501 to 38.943.
COUNTY_BOX = (-77.75, 38.45, -77.2, 39.0)

CAMPUS_FIELDS = (
    "OBJECTID", "CaseNumber", "CaseName", "CampusName", "ProjectStatus", "ZoningDistrict",
    "PlannedGFA", "RemainingGFA",
)  # fmt: skip
# The layer also holds the accounts of the staff who made and last edited a row. Never asked for.
PENDING_FIELDS = (
    "OBJECTID", "PlanningCaseNumber", "PlanningCaseType", "PlanningCaseName", "TransmittalDate",
    "StaffReportLink", "MagisterialDistrict",
)  # fmt: skip
CASE_TYPES = {"REZ": "Rezoning", "PRA": "Proffer amendment", "SUP": "Special use permit",
              "CPA": "Comprehensive plan amendment"}  # fmt: skip


def campuses_url() -> str:
    return query_url(CAMPUSES, "OBJECTID > 0", CAMPUS_FIELDS)


def pending_url() -> str:
    return query_url(PENDING, "OBJECTID > 0", PENDING_FIELDS, shapes=True)


def parse_campuses(body: bytes) -> dict[str, dict]:
    """The County's campus list by zoning case number."""
    out: dict[str, dict] = {}
    for r in rows(body, CAMPUS_FIELDS):
        case = text(r["CaseNumber"])
        if not case:
            continue  # a campus with no case on record ties to nothing
        out[case] = {
            "campus": text(r["CampusName"]) or text(r["CaseName"]),
            "status": text(r["ProjectStatus"]),
        }
    if not out:
        raise LayoutChanged("the campus list names no zoning case")
    return out


def parse_pending(body: bytes, campuses: dict[str, dict]) -> list[dict]:
    """Each pending case, with the campus the County's list ties it to."""
    out = []
    read = rows(body, PENDING_FIELDS, shapes_in=COUNTY_BOX)
    # No stand-in shape was found in this layer on December 5, 2026. The test stays on.
    set_aside_stand_ins(read, "PlanningCaseName")
    for r in read:
        number = text(r["PlanningCaseNumber"])
        if not number:
            raise LayoutChanged("a pending case has no number")
        kind = text(r["PlanningCaseType"])
        out.append(
            {
                "number": number,
                "type": CASE_TYPES.get(kind or "", kind),
                "name": text(r["PlanningCaseName"]),
                "date": day(r["TransmittalDate"]),
                "staff_report": text(r["StaffReportLink"]),
                "district": text(r["MagisterialDistrict"]),
                "campus": campuses.get(number),
                # The center of the case's boundary. The boundary itself is not kept.
                "point": r["point"],
                **({"stand_in": True} if r.get("stand_in") else {}),
            }
        )
    return sorted(out, key=lambda c: c["number"])


class PwcApplications(Collector):
    source_id = "va_pwc_applications"
    # Both lists are read whole on every run. A list the County says has not changed comes with
    # no body, and the pending cases cannot be marked without the campus list in hand. The run
    # of December 5, 2026 on the hosted database failed that way.
    conditional_requests = False

    def __init__(self) -> None:
        self._campuses: dict[str, dict] | None = None
        self._campus_copy: dict | None = None

    def urls(self) -> list[str]:
        self._campuses = None
        return [campuses_url(), pending_url()]

    def content_key(self, result: FetchResult) -> str | None:
        """The same list read on another day is not a new copy. For the pending cases that
        means the same cases with the same campuses, so a case newly on the campus list counts
        as a change."""
        if result.url.startswith(CAMPUSES):
            kept: object = parse_campuses(result.body)
        elif self._campuses is None:
            return None
        else:
            kept = parse_pending(result.body, self._campuses)
        return hashlib.sha256(json.dumps(kept, sort_keys=True).encode()).hexdigest()

    def reduce(self, result: FetchResult) -> Reduced | None:
        """The campus list is kept as it came. The pending cases are kept marked."""
        if result.url.startswith(CAMPUSES):
            self._campuses = parse_campuses(result.body)
            self._campus_copy = {"url": result.url, "retrieved_at": result.retrieved_at.isoformat()}
            return None
        if self._campuses is None:
            raise LayoutChanged("the campus list was not read, so no pending case can be marked")
        kept = {
            "campus_list": self._campus_copy,
            "cases": parse_pending(result.body, self._campuses),
        }
        return Reduced(
            body=json.dumps(kept, sort_keys=True, separators=(",", ":")).encode(),
            content_type="application/json",
            meta={
                "cases": len(kept["cases"]),
                "on_campus_list": sum(1 for c in kept["cases"] if c["campus"]),
            },
        )
