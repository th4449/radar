"""New Texas companies with data center names, from the Comptroller's active franchise taxpayers.

The Comptroller publishes every active franchise taxpayer on data.texas.gov (dataset
9cir-efmm), with its charter date and mailing address. A data center project is often formed
as its own company months before any other record. In the experiment of December 1, 2026, for
29 owners on the Comptroller's registered data center list, this file had the company first by
a median of 105 days. See docs/experiments/2026-12-01-debt-and-business-filings.md.

On the owner's word, December 1, 2026, the radar asks once a week for companies chartered in
the last 30 days whose names hold a strong term: "data center", "hyperscale", "powered land"
and the like. Thirty days, not seven, because rows arrive late. "Digital", "compute", "GPU" and
"HPC" alone are left out: they bring in marketing firms and plumbers. See
docs/sources/tx_active_franchise_taxpayers.md.

A company is a company record, never a site. Its mailing address is often a lawyer's.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from urllib.parse import urlencode

from collectors.base import Collector, FetchResult, LayoutChanged

BASE = "https://data.texas.gov/resource/9cir-efmm.json"
LOOKBACK_DAYS = 30
STRONG_TERMS = (
    "DATA CENTER", "DATACENTER", "DATA CENTRE", "DATA CTR", "DIGITAL INFRASTRUCTURE",
    "HYPERSCALE", "HYPER SCALE", "AI CAMPUS", "AI FACTORY", "AI INFRA", "AI DATA",
    "POWERED LAND", "POWERED SHELL", "TECHNOLOGY PARK", "TECH CAMPUS", "TECHNOLOGY CAMPUS",
    "CLOUD CAMPUS", "MEGASITE", "MEGA SITE", "LARGE LOAD", "STARGATE", "GIGAWATT",
)  # fmt: skip
FIELDS = (
    "taxpayer_number", "taxpayer_name", "taxpayer_city", "taxpayer_state",
    "taxpayer_county_code", "taxpayer_organizational_type", "sos_charter_date",
)  # fmt: skip


def query_url(today: dt.date) -> str:
    since = (today - dt.timedelta(days=LOOKBACK_DAYS)).isoformat()
    terms = " OR ".join(f"upper(taxpayer_name) like '%{t}%'" for t in STRONG_TERMS)
    return f"{BASE}?" + urlencode(
        {
            "$select": ",".join(FIELDS),
            "$where": f"sos_charter_date >= '{since}T00:00:00' AND ({terms})",
            "$order": "sos_charter_date DESC,taxpayer_number",
            "$limit": "1000",
        }
    )


def strong_term(name: str) -> str | None:
    upper = name.upper()
    return next((t for t in STRONG_TERMS if t in upper), None)


def parse(body: bytes) -> list[dict]:
    """Each company in the answer, checked. A row without a name or number stops the parser."""
    try:
        rows = json.loads(body)
    except ValueError as exc:
        raise LayoutChanged(f"the answer is not JSON: {exc}") from exc
    if not isinstance(rows, list):
        raise LayoutChanged("the answer is not a list of rows")
    out = []
    for r in rows:
        if not isinstance(r, dict) or not r.get("taxpayer_number") or not r.get("taxpayer_name"):
            raise LayoutChanged(f"a row has no taxpayer number or name: {str(r)[:120]}")
        charter = r.get("sos_charter_date")
        if charter is not None and (not isinstance(charter, str) or len(charter) < 10):
            raise LayoutChanged(f"a charter date is not a date: {charter!r}")
        term = strong_term(r["taxpayer_name"])
        if term is None:
            raise LayoutChanged(f"a row holds no term the radar asked for: {r['taxpayer_name']}")
        out.append(
            {
                "number": r["taxpayer_number"],
                "name": " ".join(r["taxpayer_name"].split()),
                "city": (r.get("taxpayer_city") or "").title() or None,
                "state": r.get("taxpayer_state"),
                "county_code": r.get("taxpayer_county_code"),
                "form": r.get("taxpayer_organizational_type"),
                "charter_date": charter[:10] if charter else None,
                "term": term.lower(),
            }
        )
    return out


def row_url(number: str) -> str:
    return f"{BASE}?taxpayer_number={number}"


class FranchiseTaxpayers(Collector):
    source_id = "tx_active_franchise_taxpayers"

    def __init__(self, today: dt.date | None = None) -> None:
        self.today = today or dt.datetime.now(dt.UTC).date()

    def urls(self) -> list[str]:
        return [query_url(self.today)]

    def content_key(self, result: FetchResult) -> str:
        """The same companies asked for on another day are not a new copy."""
        kept = sorted(parse(result.body), key=lambda r: r["number"])
        return hashlib.sha256(json.dumps(kept, sort_keys=True).encode()).hexdigest()
