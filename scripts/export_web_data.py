"""Write the places and sources the site shows, and the reviewers' scoring key, from config/.

    uv run python scripts/export_web_data.py

The site is built without Python, so it reads web/src/lib/places.json. That file is a copy.
config/ is the record. tests/test_web_data.py fails when the copy is out of date.

The scoring numbers go to a file of their own, web/src/lib/scoring.json, which only the
reviewers' pages load. On the owner's word of December 2, 2026, scoring is a tool for
reviewers and no public page shows it.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from pipeline.agenda_inventory import agenda_counties  # noqa: E402
from pipeline.config import load_counties, load_scoring, load_sources  # noqa: E402

OUT = REPO / "web" / "src" / "lib" / "places.json"
SCORING_OUT = REPO / "web" / "src" / "lib" / "scoring.json"
PILOT_OUT = REPO / "web" / "src" / "lib" / "pilot.json"
GUIDE = REPO / "config" / "source_guide.yaml"
STATES = (("TX", "Texas"), ("MI", "Michigan"), ("VA", "Virginia"))
# A pilot state is set up in config and in the database before any of its sources is switched
# on. The site lists it only once the radar reads a county there, so no page promises a state
# the radar does not read. Virginia's pilot: Loudoun and Prince William counties.
PILOT = frozenset({"VA"})
# A held state is read for reviewers only. The public pages never list it, whatever is read
# there. The reviewer desk does: see pilot(). The database holds the same line, in
# private.state_is_public, and a test keeps the two together. Taking a state off this list
# makes it public and needs the owner's word.
HELD = frozenset({"VA"})
# What the radar reads in a state it reads only in some counties, for the sentence that says
# so. Michigan's are local meeting agendas, the default.
PARTLY_READS = {"VA": "county land-use applications"}
AGENDA_STATES = ("TX", "MI")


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
    if all(s.counties for s in read):
        # Every read source is one county's own. The state is read only in those counties.
        known = {c.name for c in load_counties(code).counties}
        reached = {name for s in read for name in s.counties}
        if reached - known:
            raise ValueError(f"a {code} source names a county not in its list: {reached - known}")
        return sorted(reached)
    return sorted(c.name for c in load_counties(code).counties)


def state_entry(code: str, name: str) -> dict:
    counties = sorted(load_counties(code).counties, key=lambda c: c.name)
    slugs = [slug(c.name) for c in counties]
    if len(set(slugs)) != len(slugs):
        raise ValueError(f"two {name} counties share a page address")
    return {
        "code": code,
        "name": name,
        "slug": code.lower(),
        "counties": [{"fips": c.fips, "name": c.name, "slug": slug(c.name)} for c in counties],
        "read_counties": read_counties(code),
        "read_what": PARTLY_READS.get(code, "local meeting agendas"),
    }


def pilot() -> dict:
    """The held states the radar reads, for the reviewer desk only. No public page loads it."""
    return {
        "states": [
            state_entry(code, name) for code, name in STATES if code in HELD and read_counties(code)
        ]
    }


def build() -> dict:
    states = []
    for code, name in STATES:
        if code in HELD or (code in PILOT and not read_counties(code)):
            continue
        states.append(state_entry(code, name))
    # Record sources only: no trackers kept as baselines by hand, no lookup services.
    guide = yaml.safe_load(GUIDE.read_text(encoding="utf-8"))
    sources = []
    for s in load_sources().sources:
        read = s.may_fetch_automatically or s.hand_saved or s.hand_entered or s.released
        if not (s.layer == "signal" or (read and s.layer != "lookup")):
            continue
        if s.id not in guide["sources"]:
            raise ValueError(f"{s.id} has no entry in config/source_guide.yaml")
        entry = guide["sources"][s.id]
        sources.append(
            {
                "id": s.id,
                "name": s.name,
                "state": s.state,
                "url": AGENDA_LISTS.get(s.id.removeprefix(f"{s.state.lower()}_"), "").format(
                    state=s.state.lower()
                )
                or str(s.url),
                "read": read,
                # A person saves the page or the record in a browser. No program asks the site.
                "by_hand": s.hand_saved or s.hand_entered,
                # An agency released the records to the organization. No site is asked.
                "released": s.released,
                "use": s.layer,
                "cadence": s.cadence,
                # Why a source is not read: its terms bar a program, the site refuses the
                # reader, or its terms are not checked yet.
                "status": "read" if read else s.robots_status,
                "kind": entry["kind"],
                "publisher": entry["publisher"],
                "record": entry["record"],
                "cannot": entry["cannot"],
            }
        )
    kinds = [{"id": k, "name": v["name"], "about": v["about"]} for k, v in guide["kinds"].items()]
    if {s["kind"] for s in sources} - set(guide["kinds"]):
        raise ValueError("a source's kind is not listed under kinds in the guide")
    # Only Texas and Michigan have an agenda inventory.
    agendas = {
        s["code"]: agenda_governments(s["code"]) for s in states if s["code"] in AGENDA_STATES
    }
    return {
        "states": states,
        "sources": sources,
        "source_kinds": kinds,
        "agendas": agendas,
        "transcripts": transcripts({c["fips"] for s in states for c in s["counties"]}),
    }


TRANSCRIPT_LIST = REPO / "config" / "citizenportal_places.csv"
_CLOSED_PATHS = ("/auth/", "/signup", "/free/signup", "/go")


def transcripts(known: set[str], path: Path | None = None) -> dict[str, str]:
    """County code to its Citizen Portal page, from the list a person keeps by hand.

    The site only links to these pages. A row is refused when the county is not one the site
    has a page for, the address is not on citizenportal.ai, the address is one the service's
    robots file closes, or nobody recorded when they checked it.
    """
    import csv
    from urllib.parse import urlsplit

    out: dict[str, str] = {}
    lines = [
        line
        for line in (path or TRANSCRIPT_LIST).read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    for row in csv.DictReader(lines):
        fips, url = row["county_fips"].strip(), row["url"].strip()
        parts = urlsplit(url)
        if fips not in known:
            raise ValueError(f"{fips} is not a county the site has a page for")
        if parts.scheme != "https" or parts.netloc != "citizenportal.ai":
            raise ValueError(f"{url} is not a page on citizenportal.ai")
        if parts.path.startswith(_CLOSED_PATHS) or "fromTopic=" in parts.query:
            raise ValueError(f"{url} is closed by the service's robots file")
        if not row["checked_on"].strip() or not row["checked_by"].strip():
            raise ValueError(f"{url} has no record of who checked it and when")
        if fips in out:
            raise ValueError(f"{fips} is listed twice")
        out[fips] = url
    return out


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
    SCORING_OUT.write_text(json.dumps(scoring(), indent=2) + "\n", encoding="utf-8")
    PILOT_OUT.write_text(json.dumps(pilot(), indent=2) + "\n", encoding="utf-8")
    print(
        f"wrote {OUT.relative_to(REPO)}, {SCORING_OUT.relative_to(REPO)} and "
        f"{PILOT_OUT.relative_to(REPO)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
