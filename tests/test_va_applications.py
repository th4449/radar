"""Virginia land-use applications from two counties' map services, read from saved answers.

Loudoun's fixtures are the radar's own two queries of December 2, 2026. The legislative one
was asked for all dates, so it holds older rows than a weekly run will see. Every letter's
free-text description in the plans fixture was replaced, because two named a person or a
phone number. Prince William's fixtures are cut from copies the data center map project saved
by hand on November 2, 2026: the whole campus list and 21 of 133 pending cases.

Each case row also holds its boundary, as the three case layers gave it on December 5, 2026 to
the radar's own queries: in longitude and latitude, thinned to about ten meters. The rows
themselves are as they were.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from collectors.arcgis import center, day, query_url, rows, set_aside_stand_ins
from collectors.base import Fetcher, FetchResult, LayoutChanged, LocalArchive
from collectors.va import loudoun_applications as loudoun
from collectors.va import pwc_applications as pwc
from pipeline.config import load_sources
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


def test_a_boundary_is_kept_as_the_center_of_its_largest_part():
    box = (-78.0, 38.0, -77.0, 40.0)
    square = [[-77.5, 39.0], [-77.5, 39.2], [-77.3, 39.2], [-77.3, 39.0], [-77.5, 39.0]]
    speck = [[-77.9, 38.1], [-77.9, 38.11], [-77.89, 38.11], [-77.89, 38.1], [-77.9, 38.1]]
    assert center({"rings": [square]}, box) == {"lon": -77.4, "lat": 39.1}
    assert center({"rings": [speck, square]}, box) == {"lon": -77.4, "lat": 39.1}
    # The same ring drawn the other way round is the same place.
    assert center({"rings": [square[::-1]]}, box) == {"lon": -77.4, "lat": 39.1}


def test_no_point_is_kept_where_none_can_be_trusted():
    box = (-78.0, 38.0, -77.0, 40.0)
    assert center(None, box) is None
    assert center({}, box) is None
    assert center({"rings": []}, box) is None
    assert center({"rings": [[[-77.5, 39.0], [-77.4, 39.0]]]}, box) is None
    assert center({"rings": [[["a", "b"], [1, 2], [3, 4]]]}, box) is None
    # A service that ignored the request for longitude and latitude answers in feet.
    feet = [[11700000, 7100000], [11700000, 7100500], [11700500, 7100500], [11700000, 7100000]]
    assert center({"rings": [feet]}, box) is None
    # A place outside the county's own box is not kept either.
    away = [[-80.0, 39.0], [-80.0, 39.2], [-79.8, 39.2], [-79.8, 39.0], [-80.0, 39.0]]
    assert center({"rings": [away]}, box) is None


def test_one_shape_shared_by_unrelated_records_gives_no_point():
    """Loudoun's map draws records it has not placed on one small shape in Leesburg. On December
    5, 2026 five published alerts sat on it, in a neighborhood with no data center case."""
    spot, park, other = (
        {"lon": -77.57832, "lat": 39.11724},
        {"lon": -77.43751, "lat": 38.98131},
        {"lon": -77.41868, "lat": 38.98539},
    )
    found = [
        {"name": "YONDR-TARRING", "point": dict(spot)},
        {"name": "Yondr - Tarring", "point": dict(spot)},
        {"name": "Data Center Standards and Locations Phase 2", "point": dict(spot)},
        {"name": "Belmont Innovation Campus", "point": dict(spot)},
        {"name": "Compass Creek Section 4", "point": dict(spot)},
        # One project's five filings on its own land.
        *({"name": n, "point": dict(park)} for n in ["Loudoun Business Park"] * 4),
        {"name": "LOUDOUN BUSINESS PARK", "point": dict(park)},
        # Two names on one parcel, and a row with no name.
        {"name": "110 Terminal Drive Data Center", "point": dict(other)},
        {"name": "Terminal Drive Buffer Waiver", "point": dict(other)},
        {"name": None, "point": dict(other)},
        {"name": "No boundary at all", "point": None},
    ]
    assert set_aside_stand_ins(found, "name") == 5
    assert [r["point"] for r in found[:5]] == [None] * 5
    assert all(r["stand_in"] is True for r in found[:5])
    assert all(r["point"] == park for r in found[5:10])
    assert all(r["point"] == other for r in found[10:13])
    assert all("stand_in" not in r for r in found[5:])

    # Under four unrelated names nothing is set aside, unless the source's note records the spot.
    few = [{"name": n, "point": dict(spot)} for n in ("Yondr", "Belmont", "Compass")]
    assert set_aside_stand_ins(few, "name") == 0
    near = {"lon": -77.5783, "lat": 39.1172}  # the same shape, thinned a little differently
    one = [{"name": "Yondr", "point": near}, {"name": "Elsewhere", "point": dict(park)}]
    assert set_aside_stand_ins(one, "name", known=((-77.57832, 39.11724),)) == 1
    assert one[0]["point"] is None and one[0]["stand_in"] is True
    assert one[1]["point"] == park


def test_loudouns_stand_in_shape_is_set_aside_and_real_boundaries_are_kept():
    filed = loudoun.parse(read("va_loudoun_applications/plans.json"), loudoun.PLANS)
    aside = [r for r in filed if r.get("stand_in")]
    assert len(aside) == 20 and all(r["point"] is None for r in aside)
    numbers = {r["number"] for r in aside}
    # The five that were public alerts with a marker in Leesburg, two of them countywide rules.
    assert {
        "LEGI-2025-0049", "SPEX-2025-0128", "PMTG-2025-0197", "ZOAM-2025-0002", "CPAM-2025-0001",
    } <= numbers  # fmt: skip
    kept = [r for r in filed if not r.get("stand_in")]
    assert len(kept) == 128 and all(r["point"] for r in kept)
    assert all(
        abs(r["point"]["lon"] - loudoun.STAND_INS[0][0]) > 0.01
        or abs(r["point"]["lat"] - loudoun.STAND_INS[0][1]) > 0.01
        for r in kept
    )
    approved = loudoun.parse(read("va_loudoun_applications/legislative.json"), loudoun.LEGISLATIVE)
    assert not any(r.get("stand_in") for r in approved)
    cases = pwc.parse_pending(read("va_pwc_applications/pending.json"), {})
    assert len(cases) == 21 and not any(c.get("stand_in") for c in cases)

    out = loudoun_applications_list(
        doc(
            "va_loudoun_applications",
            loudoun.plans_url(TODAY),
            read("va_loudoun_applications/plans.json"),
        ),
        rules(),
    )
    by_number = {d.extracted["row"]["number"]: d.extracted for d in out.drafts}
    yondr = by_number["LEGI-2025-0049"]
    assert yondr["place"] is None and "stand-in shape" in yondr["no_place"]
    park = by_number["LEGI-2025-0034"]
    assert park["place"]["lon"] == -77.43751 and "no_place" not in park


def test_a_query_asks_for_boundaries_only_when_told_to():
    plain = parse_qs(urlsplit(query_url("https://h/layer/0", "1=1", ("OBJECTID",))).query)
    assert plain["returnGeometry"] == ["false"] and "outSR" not in plain
    shaped = parse_qs(
        urlsplit(query_url("https://h/layer/0", "1=1", ("OBJECTID",), shapes=True)).query
    )
    assert shaped["returnGeometry"] == ["true"]
    assert shaped["outSR"] == ["4326"]  # longitude and latitude
    assert shaped["maxAllowableOffset"] == ["0.0001"]  # thinned to about ten meters
    body = b'{"features": [{"attributes": {"OBJECTID": 1}}]}'
    assert rows(body, ("OBJECTID",)) == [{"OBJECTID": 1}]
    assert rows(body, ("OBJECTID",), shapes_in=(-78.0, 38.0, -77.0, 40.0)) == [
        {"OBJECTID": 1, "point": None}
    ]


def test_each_countys_box_holds_the_county_and_not_the_other():
    outlines = json.loads((FIXTURES.parents[1] / "web/public/geo/counties.json").read_text())

    def corners(fips: str) -> list[list[float]]:
        found: list[list[float]] = []

        def walk(c: list) -> None:
            if isinstance(c[0], (int, float)):
                found.append(c)
            else:
                for part in c:
                    walk(part)

        shape = next(f for f in outlines["features"] if f["properties"]["fips"] == fips)
        walk(shape["geometry"]["coordinates"])
        return found

    for module in (loudoun, pwc):
        west, south, east, north = module.COUNTY_BOX
        own = corners(module.COUNTY_FIPS)
        assert all(west <= x <= east and south <= y <= north for x, y in own)
        assert north - south < 0.7 and east - west < 0.8  # a county, not a state


# --- Loudoun ------------------------------------------------------------------------------------


def test_loudoun_asks_for_two_years_of_named_fields_and_no_staff_names():
    for url in loudoun.LoudounApplications(today=TODAY).urls():
        q = parse_qs(urlsplit(url).query)
        assert "DATE '2024-12-02'" in q["where"][0]
        assert "'%DATA CENTER%'" in q["where"][0]
        assert q["returnGeometry"] == ["true"] and q["outSR"] == ["4326"]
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
    # Every row's boundary gives one point, inside the County. The rows on the County's
    # stand-in shape give none.
    west, south, east, north = loudoun.COUNTY_BOX
    for row in approved + filed:
        if row.get("stand_in"):
            assert row["point"] is None
            continue
        assert west <= row["point"]["lon"] <= east and south <= row["point"]["lat"] <= north
    assert permit["point"] == {"lon": -77.43751, "lat": 38.98131}


def test_a_loudoun_row_with_no_boundary_is_still_read():
    answer = json.loads(read("va_loudoun_applications/plans.json"))
    for feature in answer["features"]:
        del feature["geometry"]
    bare = json.dumps(answer).encode()
    filed = loudoun.parse(bare, loudoun.PLANS)
    assert len(filed) == 148 and all(r["point"] is None for r in filed)
    out = loudoun_applications_list(
        doc("va_loudoun_applications", loudoun.plans_url(TODAY), bare), rules()
    )
    assert 20 <= len(out.drafts) <= 35
    assert all("place" not in d.extracted for d in out.drafts)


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
    # Where the County's map draws it. Said as a place on a map, not as a building.
    assert permit.extracted["place"] == {
        "lon": -77.43751,
        "lat": 38.98131,
        "from": "the center of the application's boundary on Loudoun County's map. "
        "A boundary can take in more land than any building.",
    }
    # A place, not a point: it puts a site on the map and never groups records.
    assert all("place" in d.extracted and "point" not in d.extracted for d in out.drafts)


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
    west, south, east, north = pwc.COUNTY_BOX
    for case in cases:
        assert west <= case["point"]["lon"] <= east and south <= case["point"]["lat"] <= north


def test_prince_william_asks_for_boundaries_of_cases_and_not_of_campuses():
    cases = parse_qs(urlsplit(pwc.pending_url()).query)
    assert cases["returnGeometry"] == ["true"] and cases["outSR"] == ["4326"]
    listed = parse_qs(urlsplit(pwc.campuses_url()).query)
    assert listed["returnGeometry"] == ["false"]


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
    point = vulcan.extracted["place"]
    assert point["from"] == (
        "the center of the case's boundary on Prince William County's map. "
        "A boundary can take in more land than any building."
    )
    assert -77.75 <= point["lon"] <= -77.2 and 38.45 <= point["lat"] <= 39.0
    # A place, not a point: it puts a site on the map and never groups records.
    assert all("place" in d.extracted and "point" not in d.extracted for d in out.drafts)


def test_a_stored_prince_william_copy_from_before_boundaries_is_still_read():
    kept = json.loads(extract())
    for case in kept["cases"]:
        del case["point"]
    out = pwc_applications_list(
        doc("va_pwc_applications", pwc.pending_url(), json.dumps(kept).encode()), rules()
    )
    assert len(out.drafts) == 13 and all("place" not in d.extracted for d in out.drafts)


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
    src = load_sources().by_id("va_pwc_applications")
    assert src.may_fetch_automatically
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
    assert all(set(c["point"]) == {"lon", "lat"} for c in kept["cases"])
    assert "rings" not in json.dumps(kept)  # the point is kept, the boundary is not
    assert stored[pwc.pending_url()].raw_meta["on_campus_list"] == 13
    assert "original_kept" not in stored[pwc.campuses_url()].raw_meta  # kept as it came


def _county(bodies: dict[str, bytes]) -> Site:
    """The County's host as it behaves: each answer has a tag, and a request that carries the
    tag of an unchanged answer gets "not modified" and no body."""

    def answer(url: str):
        def respond(request: httpx.Request) -> httpx.Response:
            tag = f'"{len(bodies[url])}"'
            if request.headers.get("If-None-Match") == tag:
                return httpx.Response(304)
            return httpx.Response(200, content=bodies[url], headers={"ETag": tag})

        return respond

    return Site({url: answer(url) for url in bodies}, robots=404)


def test_a_later_run_reads_the_campus_list_again_even_when_it_has_not_changed(tmp_path):
    """The run of December 5, 2026 on the hosted database failed here. The County answered
    "not modified" for the campus list, the list was skipped, and no case could be marked."""
    bodies = {
        pwc.campuses_url(): read("va_pwc_applications/campuses.json"),
        pwc.pending_url(): read("va_pwc_applications/pending.json"),
    }
    web = _county(bodies)
    src = load_sources().by_id("va_pwc_applications")
    sink, store = MemorySink(), LocalArchive(tmp_path)

    def run():
        clock = FakeClock()
        with Fetcher(
            src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
        ) as f:
            return pwc.PwcApplications().run(
                source=src, fetcher=f, store=store, sink=sink, runner="test"
            )

    first = run()
    assert first.status == "ok" and first.documents_new == 2

    # Nothing changed at the County. Both lists are read whole again and nothing new is kept.
    second = run()
    assert second.status == "ok", second.error
    assert second.documents_seen == 2 and second.documents_new == 0
    assert not any(r.headers.get("If-None-Match") for r in web.requests)

    # The pending cases change and the campus list does not. The cases are still marked.
    answer = json.loads(bodies[pwc.pending_url()])
    answer["features"] = answer["features"][:-1]
    bodies[pwc.pending_url()] = json.dumps(answer).encode()
    third = run()
    assert third.status == "ok", third.error
    assert third.documents_new == 1
    newest = sink.find(src, pwc.pending_url())
    kept = json.loads((tmp_path / newest.storage_path).read_bytes())
    assert len(kept["cases"]) == 20 and sum(1 for c in kept["cases"] if c["campus"]) >= 12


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


def test_both_virginia_counties_are_read():
    """Loudoun is read on the owner's word of December 2, 2026. Prince William's terms ask for an
    indemnity. The owner accepted them on December 4, 2026, so it is read too."""
    from collectors.run import REGISTRY

    by_id = {s.id: s for s in load_sources().sources}
    for sid in ("va_loudoun_applications", "va_pwc_applications"):
        source = by_id[sid]
        assert source.state == "VA" and source.method == "http"
        assert source.may_fetch_automatically and source.cadence == "weekly"
        assert sid in REGISTRY
        # A stored copy can name a person, so it is closed to reviewers from the start.
        assert source.personal_rows
        assert (FIXTURES.parents[1] / "docs" / "sources" / f"{sid}.md").exists()
    assert "2026-12-04" in by_id["va_pwc_applications"].notes
