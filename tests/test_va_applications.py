"""Virginia land-use applications from two counties' map services, read from saved answers.

Loudoun's fixtures are the radar's own two queries of December 2, 2026. The legislative one
was asked for all dates, so it holds older rows than a weekly run will see. Every letter's
free-text description in the plans fixture was replaced, because two named a person or a
phone number. Prince William's fixtures are cut from copies the data center map project saved
by hand on November 2, 2026: the whole campus list and 21 of 133 pending cases.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from collectors.arcgis import day, rows
from collectors.base import Fetcher, FetchResult, LayoutChanged, LocalArchive
from collectors.va import loudoun_applications as loudoun
from collectors.va import pwc_applications as pwc
from pipeline.config import Source, load_sources
from pipeline.signals import Doc, Rules, loudoun_applications_list, pwc_applications_list
from pipeline.store import MemorySink

from .helpers import CONTACT, FakeClock, Site

FIXTURES = Path(__file__).parent / "fixtures"
TODAY = dt.date(2026, 12, 2)


def read(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def doc(source: str, url: str, body: bytes) -> Doc:
    return Doc(source, url, dt.datetime(2026, 12, 2, tzinfo=dt.UTC), "0" * 64, "", {}, body)


def rules() -> Rules:
    return Rules(listings={}, known_organizations=[])


# --- the map service ----------------------------------------------------------------------------


def test_a_refused_or_cut_answer_stops_the_reader():
    with pytest.raises(LayoutChanged, match="refused the query"):
        rows(b'{"error": {"code": 400, "message": "Invalid query"}}', ("OBJECTID",))
    with pytest.raises(LayoutChanged, match="cut the answer short"):
        rows(b'{"features": [], "exceededTransferLimit": true}', ("OBJECTID",))
    with pytest.raises(LayoutChanged, match="lacks the field"):
        rows(b'{"features": [{"attributes": {"OBJECTID": 1}}]}', ("OBJECTID", "PlanName"))
    with pytest.raises(LayoutChanged, match="not JSON"):
        rows(b"<html>", ("OBJECTID",))


def test_a_date_in_milliseconds_reads_as_a_day():
    assert day(1692803865000) == "2023-08-23"
    assert day(None) is None


# --- Loudoun ------------------------------------------------------------------------------------


def test_loudoun_asks_for_two_years_of_named_fields_and_no_staff_names():
    for url in loudoun.LoudounApplications(today=TODAY).urls():
        q = parse_qs(urlsplit(url).query)
        assert "DATE '2024-12-02'" in q["where"][0]
        assert "'%DATA CENTER%'" in q["where"][0]
        assert q["returnGeometry"] == ["false"]
        assert "Assigned" not in q["outFields"][0] and q["outFields"][0] != "*"


def test_loudoun_rows_read_the_same_way_from_both_layers():
    approved = loudoun.parse(read("va_loudoun_applications/legislative.json"), loudoun.LEGISLATIVE)
    filed = loudoun.parse(read("va_loudoun_applications/plans.json"), loudoun.PLANS)
    assert len(approved) == 41 and len(filed) == 148
    assert {r["date_is"] for r in approved} == {"approved"}
    assert {r["date_is"] for r in filed} == {"filed"}
    permit = next(r for r in filed if r["number"] == "CMPT-2025-0008")
    assert permit["type"] == "Commission Permit" and permit["date"] == "2025-07-09"
    assert permit["page"].startswith("https://loudouncountyvaeg.tylerhost.net/")


def test_loudoun_signals_are_land_use_decisions_only_and_never_quote_free_text():
    url = loudoun.plans_url(TODAY)
    out = loudoun_applications_list(
        doc("va_loudoun_applications", url, read("va_loudoun_applications/plans.json")), rules()
    )
    assert out.records == 148
    kinds = {d.extracted["row"]["type"] for d in out.drafts}
    assert "Special Exception" in kinds and "Commission Permit" in kinds
    assert not kinds & {"Engineering Plan", "Plat", "Performance Bond", "Zoning Correspondence"}
    assert 20 <= len(out.drafts) <= 35
    for d in out.drafts:
        assert d.signal_type == "zoning_application"
        assert d.county_fips == "51107"
        assert d.party is None
        assert "description" not in json.dumps(d.extracted["row"])
        assert not any("text" in r for r in d.extracted["reasons"])
        assert "planned" not in d.summary.lower() and "is coming" not in d.summary.lower()
    permit = next(d for d in out.drafts if "CMPT-2025-0008" in d.key)
    assert permit.summary == (
        'Loudoun County lists Commission Permit CMPT-2025-0008, "Loudoun Business Park", '
        "filed on July 9, 2025."
    )
    assert permit.event_date == dt.date(2025, 7, 9)


def test_a_filing_and_its_approval_are_two_records():
    filed = loudoun_applications_list(
        doc("va_loudoun_applications", loudoun.plans_url(TODAY),
            read("va_loudoun_applications/plans.json")), rules())  # fmt: skip
    approved = loudoun_applications_list(
        doc("va_loudoun_applications", loudoun.legislative_url(TODAY),
            read("va_loudoun_applications/legislative.json")), rules())  # fmt: skip
    assert approved.drafts and all(d.key.endswith(":approved") for d in approved.drafts)
    assert not {d.key for d in filed.drafts} & {d.key for d in approved.drafts}


# --- Prince William -----------------------------------------------------------------------------


def test_the_countys_own_number_holds_an_application_to_a_site():
    """A signal with no company, no point and no project name makes no site, and a record on no
    site never reaches a reviewer. The County's application number is a project number. It holds
    a filing and its approval to one site, and names no person."""
    from pipeline.cluster import Item, assign
    from pipeline.config import load_scoring
    from pipeline.sites import _names

    out = loudoun_applications_list(
        doc("va_loudoun_applications", loudoun.plans_url(TODAY),
            read("va_loudoun_applications/plans.json")), rules())  # fmt: skip
    assert out.drafts
    for d in out.drafts:
        assert _names(d.extracted) == frozenset({d.extracted["row"]["number"]})
    items = [
        Item(n, "51107", None, None, _names(d.extracted), d.event_date)
        for n, d in enumerate(out.drafts)
    ]
    plan = assign(items, [], load_scoring().clustering)
    assert plan.unanchored == []
    numbers = {d.extracted["row"]["number"] for d in out.drafts}
    assert len(plan.new_sites) == len(numbers)


def campuses() -> dict:
    return pwc.parse_campuses(read("va_pwc_applications/campuses.json"))


def test_the_campus_list_ties_cases_to_data_centers():
    listed = campuses()
    assert len(listed) == 63
    assert listed["REZ2022-00036"] == {"campus": "Compass Data Centers", "status": "Pending"}
    cases = pwc.parse_pending(read("va_pwc_applications/pending.json"), listed)
    assert len(cases) == 21
    assert sum(1 for c in cases if c["campus"]) == 13
    vulcan = next(c for c in cases if c["number"] == "REZ2022-00031")
    assert vulcan["name"] == "Vulcan" and vulcan["campus"]["campus"] == "Ashton Data Center"
    assert vulcan["type"] == "Rezoning"


def extract() -> bytes:
    cases = pwc.parse_pending(read("va_pwc_applications/pending.json"), campuses())
    return json.dumps({"campus_list": {"url": pwc.campuses_url()}, "cases": cases}).encode()


def test_prince_william_signals_are_the_cases_the_county_ties_to_a_campus():
    out = pwc_applications_list(doc("va_pwc_applications", pwc.pending_url(), extract()), rules())
    assert out.records == 21 and len(out.drafts) == 13 and out.no_reason == 8
    vulcan = next(d for d in out.drafts if d.key == "pwc:REZ2022-00031")
    assert vulcan.county_fips == "51153" and vulcan.signal_type == "zoning_application"
    assert vulcan.summary.endswith(
        'The County\'s data center campus list names it: "Ashton Data Center".'
    )
    assert vulcan.extracted["reasons"][-1]["field"] == "the County's data center campus list"
    assert vulcan.extracted["page"].endswith("REZ2022-00031.pdf")
    assert vulcan.extracted["project_numbers"] == ["REZ2022-00031"]


def test_the_campus_list_itself_makes_no_signal():
    out = pwc_applications_list(
        doc("va_pwc_applications", pwc.campuses_url(), read("va_pwc_applications/campuses.json")),
        rules(),
    )
    assert out.drafts == [] and out.records == 0


def test_a_run_reads_the_campus_list_first_and_stores_marked_cases(tmp_path):
    web = Site(
        {
            pwc.campuses_url(): httpx.Response(
                200, content=read("va_pwc_applications/campuses.json")
            ),
            pwc.pending_url(): httpx.Response(
                200, content=read("va_pwc_applications/pending.json")
            ),
        },
        robots=404,  # the host publishes no robots file
    )
    # The source is switched off in config. The test runs it as it will be once switched on.
    off = next(s for s in load_sources().sources if s.id == "va_pwc_applications")
    assert not off.may_fetch_automatically
    src = Source.model_validate({**off.model_dump(mode="json"), "method": "http"})
    clock, sink = FakeClock(), MemorySink()
    with Fetcher(
        src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
    ) as f:
        summary = pwc.PwcApplications().run(
            source=src, fetcher=f, store=LocalArchive(tmp_path), sink=sink, runner="test"
        )
    assert summary.status == "ok", summary.error
    assert web.page_urls() == [pwc.campuses_url(), pwc.pending_url()]
    assert all(pause >= 5 for pause in clock.sleeps)
    stored = {d.url: d for d in sink.documents.values()}
    kept = json.loads((tmp_path / stored[pwc.pending_url()].storage_path).read_bytes())
    assert sum(1 for c in kept["cases"] if c["campus"]) == 13
    assert stored[pwc.pending_url()].raw_meta["on_campus_list"] == 13
    assert "original_kept" not in stored[pwc.campuses_url()].raw_meta  # kept as it came


def test_pending_cases_without_the_campus_list_stop_the_run():
    collector = pwc.PwcApplications()
    collector.urls()
    url = pwc.pending_url()
    body = read("va_pwc_applications/pending.json")
    result = FetchResult(
        url, url, 200, "application/json", None, None, body, dt.datetime.now(dt.UTC)
    )
    with pytest.raises(LayoutChanged, match="campus list was not read"):
        collector.reduce(result)


def test_loudoun_is_read_and_prince_william_waits_on_its_terms():
    """Loudoun is read for reviewers on the owner's word of December 2, 2026. Prince William's
    terms ask for an indemnity the owner has not accepted, so no program reads it."""
    from collectors.run import REGISTRY

    by_id = {s.id: s for s in load_sources().sources}
    loudoun_source = by_id["va_loudoun_applications"]
    assert loudoun_source.state == "VA" and loudoun_source.may_fetch_automatically
    assert "va_loudoun_applications" in REGISTRY
    held = by_id["va_pwc_applications"]
    assert held.method == "manual" and not held.may_fetch_automatically
    assert "va_pwc_applications" not in REGISTRY
    for sid in by_id.keys() & {"va_loudoun_applications", "va_pwc_applications"}:
        assert (FIXTURES.parents[1] / "docs" / "sources" / f"{sid}.md").exists()
