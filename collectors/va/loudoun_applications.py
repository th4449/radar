"""Loudoun County land-use applications that say "data center", from the County's map service.

Loudoun County, Virginia publishes two layers on its GIS host, logis.loudoun.gov:

- Legislative Applications: approved rezonings, special exceptions, commission permits and
  plan amendments, with the approval date and a description.
- LOLA plans: every plan and application the County tracks, with its type, status and the date
  it was filed. That includes applications still in review.

The radar asks each layer for rows whose own name or description says "data center", dated in
the last two years. It names only the fields it keeps. The plans layer also holds the name and
email of the County employee a plan is assigned to. Those two fields are never asked for.

Each row comes with the boundary the County draws for it. One point is kept from it, the center
of its largest part, so a site can be shown where the County's map shows the application. See
collectors/arcgis.py.

The plans layer draws records it has not placed on one stand-in shape in Leesburg. A record on
it keeps no point: a marker there would show a data center case in a neighborhood that has none.

The host publishes no robots file. The County's GIS disclaimer covers liability only. See
docs/sources/va_loudoun_applications.md. The records carry no applicant. A reviewer opens the
County's own record page, which the plan's id leads to.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json

from collectors.arcgis import day, query_url, rows, set_aside_stand_ins, text, text_filter
from collectors.base import Collector, FetchResult, LayoutChanged

HOST = "https://logis.loudoun.gov/gis/rest/services"
LEGISLATIVE = f"{HOST}/COL/PlanningZoning/MapServer/3"
PLANS = f"{HOST}/Projects/LOLA_DATA/MapServer/0"
RECORD_PAGE = "https://loudouncountyvaeg.tylerhost.net/prod/selfservice#/plan/"
TERMS = ("DATA CENTER", "DATACENTER", "DATA CTR")
WINDOW_DAYS = 730
COUNTY_FIPS = "51107"
# West, south, east, north. A point outside it is not kept. The County's outline runs from
# -77.962 to -77.328 and from 38.847 to 39.324.
COUNTY_BOX = (-78.0, 38.8, -77.3, 39.35)
# The center of the stand-in shape, as the plans layer drew it on December 5, 2026 for 20
# records under 12 unrelated names. See docs/sources/va_loudoun_applications.md.
STAND_INS = ((-77.57832, 39.11724),)

LEGISLATIVE_FIELDS = (
    "OBJECTID", "LA_APPLICATION_NUMBER", "LA_APPLICATION_NAME", "LA_PROJECT_NAME",
    "LA_APPROVAL_DATE", "LA_DESCRIPTION", "LA_APPLICATION_TYPE",
)  # fmt: skip
# AssignedTo and AssignedEmail name a County employee. They are never asked for.
PLAN_FIELDS = (
    "OBJECTID", "PlanGuid", "PlanNumber", "PlanApplicationDate", "PlanType", "PlanStatus",
    "PlanDescription", "PlanName",
)  # fmt: skip


def legislative_url(today: dt.date) -> str:
    since = (today - dt.timedelta(days=WINDOW_DAYS)).isoformat()
    words = text_filter(("LA_APPLICATION_NAME", "LA_PROJECT_NAME", "LA_DESCRIPTION"), TERMS)
    return query_url(
        LEGISLATIVE,
        f"({words}) AND LA_APPROVAL_DATE >= DATE '{since}'",
        LEGISLATIVE_FIELDS,
        shapes=True,
    )


def plans_url(today: dt.date) -> str:
    since = (today - dt.timedelta(days=WINDOW_DAYS)).isoformat()
    words = text_filter(("PlanName", "PlanDescription"), TERMS)
    return query_url(
        PLANS,
        f"({words}) AND PlanApplicationDate >= DATE '{since}'",
        PLAN_FIELDS,
        shapes=True,
    )


def is_plans(url: str) -> bool:
    return url.startswith(PLANS)


def parse(body: bytes, url: str) -> list[dict]:
    """One application per row, in the same shape for both layers."""
    out = []
    if is_plans(url):
        read = rows(body, PLAN_FIELDS, shapes_in=COUNTY_BOX)
        set_aside_stand_ins(read, "PlanName", STAND_INS)
        for r in read:
            number = text(r["PlanNumber"])
            if not number:
                raise LayoutChanged("a plan has no number")
            guid = text(r["PlanGuid"])
            out.append(
                {
                    "layer": "plans",
                    "number": number,
                    "name": text(r["PlanName"]),
                    "type": text(r["PlanType"]),
                    "status": text(r["PlanStatus"]),
                    "description": text(r["PlanDescription"]),
                    "date": day(r["PlanApplicationDate"]),
                    "date_is": "filed",
                    "page": f"{RECORD_PAGE}{guid}?tab=attachments" if guid else None,
                    "point": r["point"],
                    **({"stand_in": True} if r.get("stand_in") else {}),
                }
            )
    else:
        read = rows(body, LEGISLATIVE_FIELDS, shapes_in=COUNTY_BOX)
        set_aside_stand_ins(read, "LA_APPLICATION_NAME", STAND_INS)
        for r in read:
            number = text(r["LA_APPLICATION_NUMBER"])
            if not number:
                raise LayoutChanged("a legislative application has no number")
            out.append(
                {
                    "layer": "legislative",
                    "number": number,
                    "name": text(r["LA_APPLICATION_NAME"]) or text(r["LA_PROJECT_NAME"]),
                    "type": text(r["LA_APPLICATION_TYPE"]),
                    "status": "Approved",
                    "description": text(r["LA_DESCRIPTION"]),
                    "date": day(r["LA_APPROVAL_DATE"]),
                    "date_is": "approved",
                    "page": None,
                    "point": r["point"],
                    **({"stand_in": True} if r.get("stand_in") else {}),
                }
            )
    return sorted(out, key=lambda a: a["number"])


class LoudounApplications(Collector):
    source_id = "va_loudoun_applications"

    def __init__(self, today: dt.date | None = None) -> None:
        self.today = today or dt.datetime.now(dt.UTC).date()

    def urls(self) -> list[str]:
        return [legislative_url(self.today), plans_url(self.today)]

    def content_key(self, result: FetchResult) -> str:
        """The same applications asked for on another day are not a new copy."""
        kept = parse(result.body, result.url)
        return hashlib.sha256(json.dumps(kept, sort_keys=True).encode()).hexdigest()
