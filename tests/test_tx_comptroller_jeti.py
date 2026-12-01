"""Texas JETI applications and agreements, read from saved copies of the Comptroller's pages."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import httpx
import pytest

from collectors.base import Fetcher, FetchResult, LayoutChanged, LocalArchive
from collectors.tx.comptroller_jeti import (
    AGREEMENTS,
    ComptrollerJeti,
    detail_url,
    investment_dollars,
    parse_agreements,
    parse_detail,
)
from pipeline.config import load_sources
from pipeline.districts import district_county, name_key
from pipeline.store import MemorySink

from .helpers import CONTACT, FakeClock, Site

FIXTURES = Path(__file__).parent / "fixtures" / "tx_comptroller_jeti"


def read(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def result(url: str, body: bytes) -> FetchResult:
    return FetchResult(
        url=url,
        final_url=url,
        status=200,
        content_type="text/html; charset=UTF-8",
        etag=None,
        last_modified=None,
        body=body,
        retrieved_at=dt.datetime(2026, 12, 1, 16, 0, tzinfo=dt.UTC),
    )


def source():
    return next(s for s in load_sources().sources if s.id == "tx_comptroller_jeti")


# --- the pages ----------------------------------------------------------------------------------


def test_a_detail_page_gives_the_district_applicant_and_each_document():
    app = parse_detail(read("J0001.html"))
    assert app["number"] == "J0001"
    assert app["district"] == "Galena Park ISD"
    assert app["applicant"] == "Summit Next Gen, LLC"  # a comma in the name stays
    assert app["documents"][0] == {
        "phase": "Reporting Phase",
        "name": "2026 Biennial Report",
        "posted": "2026-09-16",
        "url": "https://assets.comptroller.texas.gov/open-data/jeti/J0001/"
        "J0001-summitnextgen-galenapark-2026biennialreport.pdf",
    }
    assert [d["phase"] for d in app["documents"]].count("Application Phase") == 4
    assert len(app["documents"]) == 8


def test_an_application_still_in_its_first_phase():
    app = parse_detail(read("J0050.html"))
    assert (app["district"], app["applicant"]) == ("Lamar CISD", "Tesla, Inc.")
    assert {d["phase"] for d in app["documents"]} == {"Application Phase"}
    assert app["documents"][-1]["name"] == "Recommendation"


def test_a_number_with_no_application_gives_nothing():
    assert parse_detail(read("J0099.html")) is None


def test_the_agreements_table_is_read_as_written():
    rows = parse_agreements(read("current-agreements.html"))
    assert len(rows) == 21
    assert rows[0] == {
        "number": "J0001",
        "applicant": "Summit Next Gen, LLC",
        "district": "Galena Park ISD",
        "project_type": "Jet Fuel Manufacturing",
        "investment": "$1.7 billion",
        "limitation": "50%",
        "jobs": "75",
    }
    plant = next(r for r in rows if r["number"] == "J0012")
    assert plant["project_type"] == "Fossil Fuel Electric Power Generation"
    assert plant["jobs"] == "N/A"  # the job rules do not apply to generation


def test_investment_text_gives_a_number_for_sorting():
    assert investment_dollars("$1.7 billion") == 1.7e9
    assert investment_dollars("$825 Million") == 825e6
    assert investment_dollars("$10 Billion") == 10e9
    assert investment_dollars("to be decided") is None


@pytest.mark.parametrize(
    ("name", "old", "new", "why"),
    [
        ("J0001.html", "<h1>Application Details</h1>", "<h1>Search</h1>", "heading"),
        ("J0001.html", "<h2>J0001, Galena Park ISD,", "<h2>Galena Park ISD,", "heading"),
        ("J0001.html", "&ndash; Posted 09/16/2026", "&ndash; 09/16/2026", "posted date"),
        ("current-agreements.html", "Minimum Required Jobs", "Jobs", "columns"),
    ],
)
def test_a_changed_layout_stops_the_parser(name, old, new, why):
    body = read(name).decode("utf-8").replace(old, new, 1).encode()
    with pytest.raises(LayoutChanged, match=why):
        if name.startswith("J"):
            parse_detail(body)
        else:
            parse_agreements(body)


def test_the_same_application_on_a_later_day_is_not_a_new_copy():
    collector = ComptrollerJeti()
    first = collector.content_key(result(detail_url(1), read("J0001.html")))
    later = collector.content_key(
        result(detail_url(1), read("J0001.html").replace(b"modifiedDate", b"changedDate"))
    )
    assert first == later


# --- the walk -----------------------------------------------------------------------------------


def html(body: bytes):
    return lambda request: httpx.Response(
        200, content=body, headers={"Content-Type": "text/html; charset=UTF-8"}
    )


def walk(tmp_path, pages: dict[int, str]) -> tuple[Site, MemorySink, object, FakeClock]:
    empty = read("J0099.html")
    routes = {AGREEMENTS: html(read("current-agreements.html"))}
    for n in range(1, 40):
        routes[detail_url(n)] = html(read(pages[n]) if n in pages else empty)
    web = Site(routes, robots="User-agent: *\nDisallow: /*/\nAllow: /economy/\n")
    clock = FakeClock()
    sink = MemorySink()
    src = source()
    with Fetcher(
        src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
    ) as fetcher:
        summary = ComptrollerJeti().run(
            source=src, fetcher=fetcher, store=LocalArchive(tmp_path), sink=sink, runner="test"
        )
    return web, sink, summary, clock


def test_the_walk_stops_after_five_numbers_in_a_row_with_no_application(tmp_path):
    web, sink, summary, clock = walk(tmp_path, {1: "J0001.html", 2: "J0012.html"})
    assert summary.status == "ok", summary.error
    assert web.page_urls() == [AGREEMENTS] + [detail_url(n) for n in range(1, 8)]
    assert all(pause >= 5 for pause in clock.sleeps)
    agent = web.requests[0].headers["user-agent"]
    assert agent.startswith("DataCenterRadar/") and CONTACT in agent


def test_a_gap_of_four_does_not_end_the_walk(tmp_path):
    web, _sink, summary, _clock = walk(tmp_path, {1: "J0001.html", 6: "J0050.html"})
    assert summary.status == "ok", summary.error
    assert web.page_urls()[-1] == detail_url(11)


def test_the_walk_never_asks_for_the_held_hosts(tmp_path):
    web, _sink, _summary, _clock = walk(tmp_path, {1: "J0001.html"})
    assert {httpx.URL(u).host for u in web.urls()} == {"comptroller.texas.gov"}


def test_a_walk_reads_every_page_even_when_it_has_not_changed():
    assert ComptrollerJeti.conditional_requests is False


def test_the_source_is_cleared_for_the_fetcher():
    src = source()
    assert src.may_fetch_automatically
    assert (FIXTURES.parents[2] / "docs" / "sources" / f"{src.id}.md").exists()


# --- districts and counties ---------------------------------------------------------------------


def test_every_form_of_a_consolidated_district_name_is_one_name():
    assert name_key("Lamar CISD") == name_key("Lamar Cons ISD") == "lamar isd"
    assert name_key("Goose Creek") == name_key("Goose Creek Consolidated ISD")


@pytest.mark.parametrize(
    ("district", "fips"),
    [
        ("Galena Park ISD", "48201"),  # Harris
        ("Palacios ISD", "48321"),  # Matagorda, where arithmetic on the number goes wrong
        ("Stanton ISD", "48317"),  # Martin
        ("Canutillo ISD", "48141"),  # El Paso, which TEA sorts before Ellis
        ("Lamar CISD", "48157"),  # Fort Bend
        ("Goose Creek", "48201"),
        ("Bloomington ISD", "48469"),  # Victoria
    ],
)
def test_a_district_gives_its_home_county(district, fips):
    assert district_county(district) == fips


def test_a_name_that_matches_no_district_gives_no_county():
    assert district_county("Nowhere ISD") is None
