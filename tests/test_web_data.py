"""The site's copy of the places and sources matches config/."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "export_web_data", REPO / "scripts/export_web_data.py"
)
export = importlib.util.module_from_spec(spec)
spec.loader.exec_module(export)


def test_the_sites_copy_is_current():
    assert json.loads(export.OUT.read_text(encoding="utf-8")) == export.build(), (
        "run: uv run python scripts/export_web_data.py"
    )


def test_the_site_gets_no_scoring_number():
    """On the owner's word of December 2, 2026 no public page shows scoring. On the owner's word
    of December 4, 2026 the reviewers' pages show none either. No file the site is built from
    holds a scoring number, and the export writes no scoring file."""
    data = export.build()
    assert "scoring" not in data
    for copy in (data, export.pilot()):
        text = json.dumps(copy).lower()
        for word in ("points", "half_life", "threshold", "confidence", "bonus"):
            assert word not in text, word
    assert not hasattr(export, "scoring")
    assert not (REPO / "web" / "src" / "lib" / "scoring.json").exists()


def test_every_listed_source_says_who_publishes_it_and_what_a_record_cannot_say():
    data = export.build()
    kinds = {k["id"] for k in data["source_kinds"]}
    for s in data["sources"]:
        assert s["kind"] in kinds
        for field in ("publisher", "record", "cannot"):
            assert len(s[field]) > 10, (s["id"], field)
        assert s["status"] in ("read", "allowed", "restricted", "blocked", "not_checked")
        # A source that is not read never claims to be, in its own words either.
        if not s["read"]:
            assert s["status"] != "read"


def test_every_county_has_its_own_page_address():
    data = export.build()
    # Virginia lists the two counties of its pilot.
    assert [s["code"] for s in data["states"]] == ["TX", "MI", "VA"]
    assert [len(s["counties"]) for s in data["states"]] == [30, 83, 2]
    for state in data["states"]:
        slugs = [c["slug"] for c in state["counties"]]
        assert len(set(slugs)) == len(slugs)
        assert all(s and s == s.lower() and " " not in s for s in slugs)
    assert export.slug("St. Clair") == "st-clair"
    assert export.slug("Tom Green") == "tom-green"


def test_the_site_never_lists_a_source_as_read_that_may_not_be_fetched():
    data = export.build()
    read = {s["name"] for s in data["sources"] if s["read"]}
    assert "TCEQ pending air permit lists on the older site" in read
    assert "Texas newspaper public notices, including 30 day tax abatement notices" not in read
    # Michigan's two agenda sources have been read since November 30, 2026. Its state
    # sources are not: their terms bar a program.
    assert {s["name"] for s in data["sources"] if s["state"] == "MI" and s["read"]} == {
        "Meeting agendas of Michigan governments that use Legistar",
        "Meeting agendas that Michigan governments post as files on their own websites",
    }


def test_a_page_a_person_saves_is_listed_as_read_and_said_to_be_saved_by_hand():
    data = export.build()
    (lists,) = [s for s in data["sources"] if s["name"] == "Comptroller registered data centers"]
    assert lists["read"] and lists["by_hand"]
    assert [s["name"] for s in data["sources"] if s["by_hand"]] == [lists["name"]]


def test_the_site_is_told_which_counties_a_read_source_reaches():
    """Texas' statewide sources reach all 30 of its counties. Michigan's only read sources are
    local agendas, in six counties of 83. The site must not say it reads all of Michigan."""
    states = {s["code"]: s for s in export.build()["states"]}
    assert len(states["TX"]["read_counties"]) == 30
    assert states["MI"]["read_counties"] == [
        "Allegan", "Kalamazoo", "Monroe", "Oakland", "Washtenaw", "Wayne",
    ]  # fmt: skip
    assert len(states["MI"]["counties"]) == 83
    assert states["MI"]["read_what"] == "local meeting agendas"


def test_each_state_lists_the_governments_whose_agendas_are_read():
    """The site lists each government the agenda collectors read, linked to a page a person
    can read: a Legistar government's own calendar, or the agenda page on its own site.
    Never the Legistar data service, whose home page is a bare page for programmers."""
    from collectors.tx.agenda_pages import cleared_pages
    from collectors.tx.legistar import cleared_clients

    agendas = export.build()["agendas"]
    for code in ("TX", "MI"):
        rows = agendas[code]
        legistar = [r for r in rows if r["how"] == "legistar"]
        own = [r for r in rows if r["how"] == "own_site"]
        assert len(legistar) == len(cleared_clients(state=code))
        assert len(own) == len(cleared_pages(state=code))
        for r in legistar:
            assert r["url"].startswith("https://") and r["url"].endswith(
                ".legistar.com/Calendar.aspx"
            )
        assert all("webapi." not in r["url"] for r in rows)
        assert all(r["government"] and r["counties"] for r in rows)
    ann_arbor = [r for r in agendas["MI"] if r["how"] == "legistar"]
    assert [r["url"] for r in ann_arbor] == ["https://a2gov.legistar.com/Calendar.aspx"]


def test_the_agenda_sources_link_to_the_sites_own_list_not_a_file_for_programs():
    data = export.build()
    by_name = {s["name"]: s["url"] for s in data["sources"]}
    assert (
        by_name["Meeting agendas of Texas governments that use Legistar"] == "/tx/agendas/#legistar"
    )
    assert (
        by_name["Meeting agendas of Michigan governments that use Legistar"]
        == "/mi/agendas/#legistar"
    )
    assert (
        by_name["Meeting agendas that Texas governments post as files on their own websites"]
        == "/tx/agendas/#own-sites"
    )
    assert (
        by_name["Meeting agendas that Michigan governments post as files on their own websites"]
        == "/mi/agendas/#own-sites"
    )
    assert all("webapi.legistar.com" not in s["url"] for s in data["sources"])


def test_citizen_portal_links_come_only_from_rows_a_person_checked(tmp_path):
    """The site links to Citizen Portal and never reads it. A link needs a checked row."""
    import pytest

    assert export.build()["transcripts"] == {}  # nobody has checked a page yet
    head = "county_fips,url,checked_on,checked_by\n"
    known = {"48221"}

    def rows(text: str) -> dict:
        path = tmp_path / "places.csv"
        path.write_text("# a comment\n" + head + text, encoding="utf-8")
        return export.transcripts(known, path)

    good = "48221,https://citizenportal.ai/feed/1/hood-county,2026-12-03,owner\n"
    assert rows(good) == {"48221": "https://citizenportal.ai/feed/1/hood-county"}
    for bad, why in (
        ("48999,https://citizenportal.ai/feed/1/x,2026-12-03,owner\n", "not a county"),
        ("48221,https://example.com/feed/1/x,2026-12-03,owner\n", "not a page on"),
        ("48221,https://citizenportal.ai/auth/login,2026-12-03,owner\n", "closed by"),
        ("48221,https://citizenportal.ai/x?fromTopic=1,2026-12-03,owner\n", "closed by"),
        ("48221,https://citizenportal.ai/feed/1/x,,\n", "no record of who"),
        (good + good, "listed twice"),
    ):
        with pytest.raises(ValueError, match=why):
            rows(bad)


def test_a_pilot_state_is_listed_only_once_a_source_there_is_read(monkeypatch):
    """Virginia is in config and in the database. Once it is no longer held, the site lists it
    when the radar reads a county there, and then only the counties a read source reaches."""
    from pipeline import config

    monkeypatch.setattr(export, "HELD", frozenset())
    real = config.load_sources()
    off = real.model_copy(
        update={
            "sources": [
                s.model_copy(update={"method": "manual"}) if s.state == "VA" else s
                for s in real.sources
            ]
        }
    )
    monkeypatch.setattr(export, "load_sources", lambda: off)
    assert export.read_counties("VA") == []
    assert [s["code"] for s in export.build()["states"]] == ["TX", "MI"]

    monkeypatch.setattr(export, "load_sources", lambda: real)
    assert export.read_counties("VA") == ["Loudoun", "Prince William"]
    states = {s["code"]: s for s in export.build()["states"]}
    assert [c["name"] for c in states["VA"]["counties"]] == ["Loudoun", "Prince William"]
    assert states["VA"]["read_counties"] == ["Loudoun", "Prince William"]
    assert states["VA"]["slug"] == "va"
    # The pages say what is read there. It is not meeting agendas.
    assert states["VA"]["read_what"] == "county land-use applications"
    # Texas and Michigan are as they were.
    assert len(states["TX"]["read_counties"]) == 30


def test_virginia_is_public_and_no_state_is_held():
    """On the owner's word of December 4, 2026 Virginia is open: the public pages list it, with
    both counties read since Prince William was switched on. No state is read for reviewers
    only now."""
    assert not export.HELD
    built = export.build()
    assert [s["code"] for s in built["states"]] == ["TX", "MI", "VA"]
    virginia = built["states"][2]
    assert virginia["read_counties"] == ["Loudoun", "Prince William"]
    assert [c["name"] for c in virginia["counties"]] == ["Loudoun", "Prince William"]
    assert export.pilot() == {"states": []}
    # No source says the state is off the public maps any more.
    for source in built["sources"]:
        assert "not on the public maps" not in source["cannot"], source["id"]
    # The released agreements are still for reviewers, and their line says so.
    released = next(s for s in built["sources"] if s["id"] == "va_vedp_exemption_agreements")
    assert released["released"] is True
    assert "Reviewers read these records" in released["cannot"]


def test_a_held_state_is_read_and_stays_off_the_public_pages(monkeypatch):
    """A state can still be read for reviewers only, as Virginia was from December 2 to
    December 4, 2026. The public pages do not list it and the reviewer desk does."""
    monkeypatch.setattr(export, "HELD", frozenset({"VA"}))
    assert export.read_counties("VA") == ["Loudoun", "Prince William"]
    built = export.build()
    assert [s["code"] for s in built["states"]] == ["TX", "MI"]
    assert "VA" not in built["agendas"]
    held = export.pilot()["states"]
    assert [s["code"] for s in held] == ["VA"]
    assert held[0]["read_counties"] == ["Loudoun", "Prince William"]
    assert [c["name"] for c in held[0]["counties"]] == ["Loudoun", "Prince William"]


def test_the_reviewers_copy_of_held_states_is_current():
    assert json.loads(export.PILOT_OUT.read_text(encoding="utf-8")) == export.pilot(), (
        "web/src/lib/pilot.json is stale: run scripts/export_web_data.py"
    )


def test_the_sites_copy_of_company_ties_is_current():
    assert json.loads(export.TIES_OUT.read_text(encoding="utf-8")) == export.ties(), (
        "web/src/lib/ties.json is stale: run scripts/export_web_data.py"
    )


def test_every_company_tie_gives_its_reason_and_when_it_was_read():
    made = export.ties()
    assert made["operators"] and made["families"]
    for row in made["operators"] + made["families"]:
        assert row["says"] and row["checked_on"]
        if row["basis"] == "filing":
            assert row["url"].startswith("https://")
        else:
            assert row["basis"] == "file_name" and row["url"] is None


def _ties_file(tmp_path, text):
    path = tmp_path / "ties.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_a_tie_with_no_reason_no_address_or_no_date_is_refused(tmp_path):
    import pytest

    good = "company: A, LLC\n    operator: A\n    basis: filing\n    says: A filing says so.\n"
    good += "    url: https://example.gov/a\n    checked_on: 2026-12-06\n"
    assert export.ties(_ties_file(tmp_path, f"operators:\n  - {good}"))["operators"]
    for broken, why in (
        (good.replace("    says: A filing says so.\n", ""), "no words"),
        (good.replace("    url: https://example.gov/a\n", ""), "no address"),
        (good.replace("https://", "http://"), "no address"),
        (good.replace("    checked_on: 2026-12-06\n", ""), "when it was read"),
        (good.replace("basis: filing", "basis: looks_alike"), "not a reason"),
        (good.replace("basis: filing", "basis: file_name"), "not at an address"),
    ):
        with pytest.raises(ValueError, match=why):
            export.ties(_ties_file(tmp_path, f"operators:\n  - {broken}"))
    with pytest.raises(ValueError, match="twice"):
        export.ties(_ties_file(tmp_path, f"operators:\n  - {good}  - {good}"))
    with pytest.raises(ValueError, match="not a reason"):
        export.ties(
            _ties_file(
                tmp_path,
                "families:\n  - operator: A\n    family: B\n    basis: file_name\n"
                "    says: B\n    checked_on: 2026-12-06\n",
            )
        )
