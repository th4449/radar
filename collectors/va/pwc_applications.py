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

The host publishes no robots file. The County's GIS Data Portal terms disclaim liability and
ask the user to indemnify the County. That is the owner's to accept, so the source is switched
off until the owner says so. See docs/sources/va_pwc_applications.md.

Case names are the County's. Some are named for a property. A reviewer reads the County's
record before anything is said about a case.
"""

from __future__ import annotations

import json

from collectors.arcgis import day, query_url, rows, text
from collectors.base import Collector, FetchResult, LayoutChanged, Reduced

HOST = "https://gisweb.pwcva.gov/arcgis/rest/services"
CAMPUSES = f"{HOST}/CountyMapper/LandDevelopment/MapServer/11"
PENDING = f"{HOST}/Planning/Land_Development/MapServer/4"
COUNTY_FIPS = "51153"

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
    return query_url(PENDING, "OBJECTID > 0", PENDING_FIELDS)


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
    for r in rows(body, PENDING_FIELDS):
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
            }
        )
    return sorted(out, key=lambda c: c["number"])


class PwcApplications(Collector):
    source_id = "va_pwc_applications"

    def __init__(self) -> None:
        self._campuses: dict[str, dict] | None = None
        self._campus_copy: dict | None = None

    def urls(self) -> list[str]:
        self._campuses = None
        return [campuses_url(), pending_url()]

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
