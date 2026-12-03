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
    assert json.loads(export.SCORING_OUT.read_text(encoding="utf-8")) == export.scoring(), (
        "run: uv run python scripts/export_web_data.py"
    )


def test_the_public_copy_holds_no_scoring_number():
    """On the owner's word of December 2, 2026: scoring is for reviewers. The file every public
    page loads holds none of it. The reviewers' pages load their own file."""
    data = export.build()
    assert "scoring" not in data
    text = json.dumps(data).lower()
    for word in ("points", "half_life", "threshold", "confidence", "bonus"):
        assert word not in text, word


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
    # Virginia is set up and switched off, so the site does not list it yet.
    assert [s["code"] for s in data["states"]] == ["TX", "MI"]
    assert [len(s["counties"]) for s in data["states"]] == [30, 83]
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


def test_the_site_gets_the_scoring_numbers_its_key_explains():
    """The reviewer's page explains points, confidence, decay and the bonus from these."""
    from pipeline.config import load_scoring

    scoring = export.scoring()
    real = load_scoring()
    assert scoring["placeholder"] is real.placeholder
    assert scoring["points"] == {k: v.points for k, v in real.signal_types.items()}
    assert scoring["half_life_days"] == {k: v.half_life_days for k, v in real.signal_types.items()}
    assert scoring["confidence"] == real.confidence
    assert scoring["bonus"] == {
        "min_signal_types": real.multi_signal_bonus.min_signal_types,
        "window_days": real.multi_signal_bonus.window_days,
        "points": real.multi_signal_bonus.points,
    }
    assert scoring["review_threshold"] == real.thresholds.review_threshold
    # How signals are joined into sites is not part of the key, and stays out of the copy.
    assert "clustering" not in scoring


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
    assert export.read_counties("VA") == ["Loudoun"]
    states = {s["code"]: s for s in export.build()["states"]}
    assert [c["name"] for c in states["VA"]["counties"]] == ["Loudoun", "Prince William"]
    assert states["VA"]["read_counties"] == ["Loudoun"]
    assert states["VA"]["slug"] == "va"
    # The pages say what is read there. It is not meeting agendas.
    assert states["VA"]["read_what"] == "county land-use applications"
    # Texas and Michigan are as they were.
    assert len(states["TX"]["read_counties"]) == 30


def test_a_held_state_is_read_and_stays_off_the_public_pages():
    """On the owner's word of December 2, 2026: Loudoun is read so reviewers can see Virginia at
    the reviewer desk. The public pages do not list Virginia until the owner makes it public."""
    assert "VA" in export.HELD
    assert export.read_counties("VA") == ["Loudoun"]
    built = export.build()
    assert [s["code"] for s in built["states"]] == ["TX", "MI"]
    assert "VA" not in built["agendas"]
    held = export.pilot()["states"]
    assert [s["code"] for s in held] == ["VA"]
    assert held[0]["read_counties"] == ["Loudoun"]
    assert [c["name"] for c in held[0]["counties"]] == ["Loudoun", "Prince William"]
    # The Sources page still says the source is read, and that Virginia is not public.
    loudoun = next(s for s in built["sources"] if s["id"] == "va_loudoun_applications")
    assert loudoun["read"] is True
    assert "not on the public maps yet" in loudoun["cannot"]


def test_the_reviewers_copy_of_held_states_is_current():
    assert json.loads(export.PILOT_OUT.read_text(encoding="utf-8")) == export.pilot(), (
        "web/src/lib/pilot.json is stale: run scripts/export_web_data.py"
    )
