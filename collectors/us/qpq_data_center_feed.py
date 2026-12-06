"""The QPQ Tracker study's feed of money figures for Texas, Michigan and Virginia.

The study of who paid for the data centers is a project of the same organization as the radar.
On the owner's word, December 1, 2026, its site publishes a feed for the radar at
/api/v1/data-centers/feed and opens that one path to the radar's agent in its robots file.
Every other path under /api/ stays closed to every agent. See
docs/sources/us_qpq_data_center_feed.md.

For one state the feed gives what the study's payers gave in that state's filings, the largest
recipients, who are officeholders and candidates, and the state's data center measures: bills,
rules, commission cases and local decisions. The radar shows them on the state's page with the
study's own caution that it does not assert that any donation caused any outcome.

Since December 6, 2026, on the owner's word, it also keeps how each of those recipients voted
on the study's measures: the measure, the position, the day and how the measure ended.

The parser keeps what the page shows and checks every field it keeps. A missing field, a
link that leads anywhere but the study or an official site, or a figure that is not a number
stops it with LayoutChanged, and nothing is stored.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from collectors.base import Collector, FetchResult, LayoutChanged

BASE = "https://www.purchasingpolicy.org/api/v1/data-centers/feed"
STATES = ("TX", "MI", "VA")
CAUTION = "The tracker does not assert that any donation caused any outcome."

_ENTITY = re.compile(
    r"https://www\.purchasingpolicy\.org/entity/"
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
)
_STUDY_PAGE = re.compile(r"https://www\.purchasingpolicy\.org/data-centers(/[a-z-]+)?")
_WEB = re.compile(r"https?://[^\s\"'<>]+")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def feed_url(state: str) -> str:
    return f"{BASE}?state={state}"


def _text(value: Any, what: str, *, optional: bool = False) -> str | None:
    if value is None and optional:
        return None
    if not isinstance(value, str) or not value.strip():
        raise LayoutChanged(f"{what} is missing or not text")
    return " ".join(value.split())


def _number(value: Any, what: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise LayoutChanged(f"{what} is not a number")
    return float(value)


def _date(value: Any, what: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not _DATE.match(value):
        raise LayoutChanged(f"{what} is not a date")
    return value[:10]


def _link(value: Any, what: str, pattern: re.Pattern[str], *, optional: bool = False) -> str | None:
    if value is None and optional:
        return None
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise LayoutChanged(f"{what} is not a link the radar shows: {str(value)[:80]!r}")
    return value


POSITIONS = frozenset({"yea", "nay", "not_voting", "abstain", "absent", "present"})


def _votes(rows: Any) -> list[dict]:
    """A recipient's votes on the study's measures: the measure, the position, the day and how
    the measure ended. Nothing else about the vote is kept."""
    out = []
    for v in rows or []:
        if not isinstance(v, dict) or v.get("position") not in POSITIONS:
            raise LayoutChanged(f"a vote's position is not one the radar knows: {str(v)[:80]!r}")
        out.append(
            {
                "title": _text(v.get("title"), "vote measure"),
                "position": v["position"],
                "date": _date(v.get("date"), "vote date"),
                "status": _text(v.get("status"), "vote status", optional=True),
            }
        )
    return out


def parse(body: bytes, state: str) -> dict:
    """The parts of one state's feed the radar keeps, each checked."""
    try:
        feed = json.loads(body)
    except ValueError as exc:
        raise LayoutChanged(f"the feed is not JSON: {exc}") from exc
    if not isinstance(feed, dict) or not isinstance(feed.get("state"), dict):
        raise LayoutChanged("the feed has no state")
    if feed.get("caution") != CAUTION:
        raise LayoutChanged("the feed's caution has changed")
    s = feed["state"]
    if s.get("code") != state:
        raise LayoutChanged(f"asked for {state}, the feed gives {s.get('code')!r}")

    out = {
        "study_url": _link(feed.get("study_url"), "study_url", _STUDY_PAGE),
        "generated_at": _text(feed.get("generated_at"), "generated_at"),
        "money": _text(feed.get("money"), "money"),
        "caution": CAUTION,
        "state": {
            "code": state,
            "name": _text(s.get("name"), "state name"),
            "page": _link(s.get("page"), "state page", _STUDY_PAGE),
            "amount": _number(s.get("amount"), "state amount"),
            "contributions": int(_number(s.get("contributions"), "contributions")),
            "recipients": int(_number(s.get("recipients"), "recipients")),
            "first_date": _date(s.get("first_date"), "first_date"),
            "last_date": _date(s.get("last_date"), "last_date"),
            "top_payers": [
                {
                    "name": _text(p.get("family"), "payer"),
                    "amount": _number(p.get("amount"), "payer amount"),
                }
                for p in s.get("top_payers") or []
            ],
        },
        "recipients": [],
        "measures": [],
    }
    for r in feed.get("recipients") or []:
        out["recipients"].append(
            {
                "name": _text(r.get("name"), "recipient"),
                "office": _text(r.get("office"), "office", optional=True),
                "amount": _number(r.get("amount"), "recipient amount"),
                "url": _link(r.get("url"), "recipient page", _ENTITY),
                "payers": [
                    {
                        "name": _text(p.get("family"), "payer"),
                        "amount": _number(p.get("amount"), "payer amount"),
                    }
                    for p in r.get("payers") or []
                ],
                "votes": _votes(r.get("votes")),
            }
        )
    for m in feed.get("measures") or []:
        out["measures"].append(
            {
                "title": _text(m.get("title"), "measure"),
                "type": _text(m.get("type"), "measure type", optional=True),
                "status": _text(m.get("status"), "measure status", optional=True),
                "date": _date(m.get("date"), "measure date"),
                "url": _link(m.get("official_url"), "measure link", _WEB, optional=True),
            }
        )
    return out


class QpqDataCenterFeed(Collector):
    source_id = "us_qpq_data_center_feed"

    def urls(self) -> list[str]:
        return [feed_url(s) for s in STATES]

    def content_key(self, result: FetchResult) -> str:
        """Changes only when what the radar keeps changes. Raises LayoutChanged if unreadable."""
        state = result.url.rsplit("=", 1)[-1]
        kept = parse(result.body, state)
        kept.pop("generated_at")
        return hashlib.sha256(json.dumps(kept, sort_keys=True).encode()).hexdigest()
