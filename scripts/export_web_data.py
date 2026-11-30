"""Write the places, sources and scoring numbers the site shows, from the files in config/.

    uv run python scripts/export_web_data.py

The site is built without Python, so it reads web/src/lib/places.json. That file is a copy.
config/ is the record. tests/test_web_data.py fails when the copy is out of date.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from pipeline.agenda_inventory import agenda_counties  # noqa: E402
from pipeline.config import load_counties, load_scoring, load_sources  # noqa: E402

OUT = REPO / "web" / "src" / "lib" / "places.json"
STATES = (("TX", "Texas"), ("MI", "Michigan"))


def slug(name: str) -> str:
    """ "St. Clair" -> "st-clair". Used in page addresses, so it must never change for a name."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace(".", "").replace("'", "")).strip("-")


def read_counties(code: str) -> list[str]:
    """The counties a source the radar reads today reaches.

    A statewide source reaches every county the state lists. A state whose only read sources
    are local agendas is read only in the counties the agenda inventory covers.
    """
    read = [
        s
        for s in load_sources().sources
        if s.state == code and s.layer == "signal" and (s.may_fetch_automatically or s.hand_saved)
    ]
    if not read:
        return []
    if all(s.id.startswith(f"{code.lower()}_agendas_") for s in read):
        return sorted(agenda_counties(code))
    return sorted(c.name for c in load_counties(code).counties)


def build() -> dict:
    states = []
    for code, name in STATES:
        counties = sorted(load_counties(code).counties, key=lambda c: c.name)
        slugs = [slug(c.name) for c in counties]
        if len(set(slugs)) != len(slugs):
            raise ValueError(f"two {name} counties share a page address")
        states.append(
            {
                "code": code,
                "name": name,
                "slug": code.lower(),
                "counties": [
                    {"fips": c.fips, "name": c.name, "slug": slug(c.name)} for c in counties
                ],
                "read_counties": read_counties(code),
            }
        )
    # Record sources only: no trackers kept as baselines by hand, no lookup services.
    sources = [
        {
            "name": s.name,
            "state": s.state,
            "url": AGENDA_LISTS.get(s.id.removeprefix(f"{s.state.lower()}_"), "").format(
                state=s.state.lower()
            )
            or str(s.url),
            "read": s.may_fetch_automatically or s.hand_saved or s.hand_entered,
            # A person saves the page or the record in a browser. No program asks the site.
            "by_hand": s.hand_saved or s.hand_entered,
            "use": s.layer,
        }
        for s in load_sources().sources
        if s.layer == "signal"
        or ((s.may_fetch_automatically or s.hand_saved or s.hand_entered) and s.layer != "lookup")
    ]
    agendas = {code: agenda_governments(code) for code, _ in STATES}
    return {"states": states, "sources": sources, "agendas": agendas, "scoring": scoring()}


# The agenda sources link to the site's own list of the governments read, not to a data
# service for programs or a spreadsheet. The list is at /<state>/agendas/.
AGENDA_LISTS = {
    "agendas_legistar": "/{state}/agendas/#legistar",
    "agendas_own_sites": "/{state}/agendas/#own-sites",
}


def agenda_governments(code: str) -> list[dict]:
    """Each government whose agendas the radar reads today, with a page a person can read.

    The lists come from the collectors themselves, so the site names only what they read. A
    government drops off when its check is more than 180 days old, as it does for the collector.
    """
    from collectors.tx.agenda_pages import cleared_pages
    from collectors.tx.legistar import cleared_clients

    rows = [
        {
            "government": c.government,
            "counties": list(c.counties),
            "how": "legistar",
            # The government's own Legistar calendar: every meeting with its agenda.
            "url": f"https://{c.name}.legistar.com/Calendar.aspx",
            "bodies": [],
        }
        for c in cleared_clients(state=code)
    ] + [
        {
            "government": p.government,
            "counties": list(p.counties),
            "how": "own_site",
            "url": p.url,
            "bodies": sorted(set(p.bodies)),
        }
        for p in cleared_pages(state=code)
    ]
    return sorted(rows, key=lambda r: (r["counties"][0], r["government"], r["url"]))


def scoring() -> dict:
    """The numbers the reviewer's page explains beside a site's score."""
    file = load_scoring()
    return {
        "placeholder": file.placeholder,
        "points": {kind: t.points for kind, t in file.signal_types.items()},
        "half_life_days": {kind: t.half_life_days for kind, t in file.signal_types.items()},
        "confidence": dict(file.confidence),
        "bonus": {
            "min_signal_types": file.multi_signal_bonus.min_signal_types,
            "window_days": file.multi_signal_bonus.window_days,
            "points": file.multi_signal_bonus.points,
        },
        "review_threshold": file.thresholds.review_threshold,
    }


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
