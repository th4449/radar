"""The Public Utility Commission's daily filing lists, and the docket searches they lead to.

The fixtures are pages the commission served on November 30, 2026. Each filer's name and each
description that holds no term were replaced before they were saved, because many filers are
members of the public. The page shapes are the commission's.
"""

from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from collectors.base import Fetcher, FetchResult, LayoutChanged, LocalArchive
from collectors.tx.puc_interchange import (
    PucInterchange,
    county_phrase,
    daily_url,
    docket_search_url,
    parse_daily,
    parse_dockets,
)
from pipeline.config import load_sources
from pipeline.signals import Doc, Rules, puc_docket_search
from pipeline.store import MemorySink

from .helpers import CONTACT, FakeClock, Site

FIXTURES = Path(__file__).parent / "fixtures" / "tx_puc_interchange"


def read(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def result(url: str, body: bytes) -> FetchResult:
    return FetchResult(
        url=url,
        final_url=url,
        status=200,
        content_type="text/html; charset=utf-8",
        body=body,
        retrieved_at=dt.datetime(2026, 11, 30, 20, 0, tzinfo=dt.UTC),
        etag=None,
        last_modified=None,
        not_modified=False,
    )


def source():
    return next(s for s in load_sources().sources if s.id == "tx_puc_interchange")


# --- the pages ----------------------------------------------------------------------------------


def test_the_daily_list_is_read_row_by_row():
    rows = parse_daily(read("daily_2026-09-28_E.html"))
    assert len(rows) == 106
    assert [r.item for r in rows if r.control == "59475"] == ["6606", "6607", "6608"]
    (hit,) = [r for r in rows if r.control == "59475" and "DATA CENTERS" in r.description]
    assert (hit.item, hit.item_type, hit.filed, hit.utility_type) == (
        "6607", "COM", dt.date(2026, 9, 28), "E",
    )  # fmt: skip
    assert "STOP ALL DATA CENTERS NOW" in hit.description


def test_a_daily_list_with_no_term_leads_nowhere():
    collector = PucInterchange(today=dt.date(2026, 11, 30))
    url = daily_url(dt.date(2026, 11, 24))
    assert list(collector.follow(result(url, read("daily_2026-11-24_E.html")))) == []


def test_a_term_in_a_filing_leads_to_one_docket_search_for_that_day():
    collector = PucInterchange(today=dt.date(2026, 11, 30))
    url = daily_url(dt.date(2026, 9, 28))
    assert list(collector.follow(result(url, read("daily_2026-09-28_E.html")))) == [
        docket_search_url(dt.date(2026, 9, 28), "data center")
    ]


def test_each_term_found_that_day_is_searched_once():
    collector = PucInterchange(today=dt.date(2026, 11, 30))
    url = daily_url(dt.date(2026, 11, 4))
    found = list(collector.follow(result(url, read("daily_2026-11-04_E.html"))))
    assert docket_search_url(dt.date(2026, 11, 4), "data center") in found
    assert len(found) == len(set(found))


def test_the_daily_list_is_kept_as_its_matching_rows_only_with_no_filer():
    """Filers are often members of the public. The list is reduced to the rows that hold a
    term, without the filer, and the page itself is not kept."""
    collector = PucInterchange(today=dt.date(2026, 11, 30))
    url = daily_url(dt.date(2026, 9, 28))
    reduced = collector.reduce(result(url, read("daily_2026-09-28_E.html")))
    kept = json.loads(reduced.body)
    assert kept["date"] == "2026-09-28"
    assert kept["rows_read"] == 106
    assert kept["rows"] == [
        {
            "control": "59475",
            "item": "6607",
            "item_type": "COM",
            "filed": "2026-09-28",
            "description": kept["rows"][0]["description"],
            "terms": ["data center"],
        }
    ]
    assert "filer" not in json.dumps(kept).lower()
    assert "party" not in json.dumps(kept).lower()


def test_a_docket_search_gives_each_dockets_case_style():
    (row,) = parse_dockets(read("dockets_data_center_2026-09-28.html"))
    assert row.control == "59475"
    assert row.filings == 1
    assert row.utility.startswith("ONCOR ELECTRIC DELIVERY COMPANY LLC AND LCRA")
    assert row.case_style.endswith("TOM GREEN, AND WILLIAMSON COUNTIES")
    assert parse_dockets(read("dockets_none.html")) == []
    assert len(parse_dockets(read("dockets_data_center_2026-09_11.html"))) == 7


@pytest.mark.parametrize(
    "name, old, new",
    [
        ("daily_2026-09-28_E.html", b"Filing Description", b"Description"),
        ("dockets_data_center_2026-09-28.html", b"record(s) found", b"results"),
        ("dockets_data_center_2026-09-28.html", b"Case Style", b"Title"),
    ],
)
def test_a_changed_layout_stops_the_parser(name, old, new):
    body = read(name).replace(old, new)
    parse = parse_daily if name.startswith("daily") else parse_dockets
    with pytest.raises(LayoutChanged):
        parse(body)


def test_the_addresses_are_the_ones_the_site_serves():
    assert daily_url(dt.date(2026, 9, 28)) == (
        "https://interchange.puc.texas.gov/search/dailyfilings/"
        "?DateFiledFrom=2026-09-28&DateFiledTo=2026-09-28&UtilityType=E"
    )
    query = parse_qs(urlsplit(docket_search_url(dt.date(2026, 9, 28), "data center")).query)
    assert query["DateFiledFrom"] == query["DateFiledTo"] == ["09/28/2026 00:00:00"]
    assert query["FilingDescription"] == ["data center"]
    assert query["UtilityType"] == ["A"]


def test_a_run_reads_the_last_week_of_daily_electric_and_water_lists():
    collector = PucInterchange(today=dt.date(2026, 11, 30))
    urls = list(collector.urls())
    days = [dt.date(2026, 11, 30) - dt.timedelta(days=n) for n in range(7)]
    assert urls == [daily_url(d) for d in days] + [daily_url(d, "W") for d in days]


# --- end to end ---------------------------------------------------------------------------------


def run(tmp_path, sink, web: Site, today: dt.date):
    clock = FakeClock()
    src = source()
    with Fetcher(
        src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
    ) as fetcher:
        summary = PucInterchange(today=today, back_days=2).run(
            source=src, fetcher=fetcher, store=LocalArchive(tmp_path), sink=sink, runner="test"
        )
    return summary, clock


def html(body: bytes):
    return lambda request: httpx.Response(
        200, content=body, headers={"Content-Type": "text/html; charset=utf-8"}
    )


def test_the_source_is_cleared_for_the_fetcher():
    src = source()
    assert src.may_fetch_automatically
    assert (FIXTURES.parents[2] / "docs" / "sources" / f"{src.id}.md").exists()


def test_a_run_reads_the_day_then_the_one_search_it_leads_to_slowly(tmp_path):
    day = dt.date(2026, 9, 28)
    web = Site(
        {
            daily_url(day): html(read("daily_2026-09-28_E.html")),
            daily_url(day + dt.timedelta(days=1)): html(read("daily_2026-11-24_E.html")),
            # Water lists with no petition words lead nowhere.
            daily_url(day, "W"): html(read("daily_2026-11-24_E.html")),
            daily_url(day + dt.timedelta(days=1), "W"): html(read("daily_2026-11-24_E.html")),
            docket_search_url(day, "data center"): html(
                read("dockets_data_center_2026-09-28.html")
            ),
        },
        robots=404,  # the Interchange has no robots file
    )
    sink = MemorySink()
    summary, clock = run(tmp_path, sink, web, today=day + dt.timedelta(days=1))
    assert summary.status == "ok", summary.error
    assert web.page_urls() == [
        daily_url(day + dt.timedelta(days=1)),
        daily_url(day),
        daily_url(day + dt.timedelta(days=1), "W"),
        daily_url(day, "W"),
        docket_search_url(day, "data center"),
    ]
    assert all(pause >= 5 for pause in clock.sleeps)
    stored = {d.url: d for d in sink.documents.values()}
    assert "Gail" not in json.dumps([d.text for d in stored.values()])
    search = stored[docket_search_url(day, "data center")]
    assert "TOM GREEN" in search.text


# --- signals ------------------------------------------------------------------------------------


def doc(url: str, body: bytes) -> Doc:
    return Doc(
        source_id="tx_puc_interchange",
        url=url,
        retrieved_at=dt.datetime(2026, 11, 30, 20, 0, tzinfo=dt.UTC),
        sha256="0" * 64,
        text="",
        meta={},
        body=body,
    )


def test_a_docket_that_names_test_counties_gives_one_signal_in_each():
    day = dt.date(2026, 9, 28)
    rules = Rules(listings={}, known_organizations=[])
    out = puc_docket_search(
        doc(docket_search_url(day, "data center"), read("dockets_data_center_2026-09-28.html")),
        rules,
    )
    names = sorted(rules.counties["TX"].name(d.county_fips) for d in out.drafts)
    assert names == ["Burnet", "Milam", "San Saba", "Tom Green"]
    first = out.drafts[0]
    assert first.signal_type == "transmission_filing"  # a certificate for a transmission line
    assert first.event_date == day
    assert first.party.startswith("ONCOR ELECTRIC DELIVERY COMPANY LLC")
    assert first.party_kind == "company"
    # Fifteen counties are named. The filing may be about any of them, so it counts for less.
    assert first.confidence == pytest.approx(0.45)
    assert first.extracted["reference"] == "PUC docket 59475"
    assert first.extracted["page"] == (
        "https://interchange.puc.texas.gov/search/filings/?ControlNumber=59475"
    )
    assert len(first.extracted["counties_named"]) == 15
    assert "September 28, 2026" in first.summary and '"data center"' in first.summary
    assert "planned" not in first.summary
    assert len({d.key for d in out.drafts}) == 4


def test_a_docket_with_no_county_gives_no_signal_and_a_commission_office_is_held_back():
    """A rule-making or review docket names no county. Nothing is guessed."""
    day = dt.date(2026, 11, 4)
    out = puc_docket_search(
        doc(docket_search_url(day, "data center"), read("dockets_data_center_2026-11-04.html")),
        Rules(listings={}, known_organizations=[]),
    )
    assert out.drafts == []
    assert out.records == 1
    assert out.held_back + out.no_county == 1


def test_a_daily_list_makes_no_signal_of_its_own():
    day = dt.date(2026, 9, 28)
    collector = PucInterchange(today=day)
    reduced = collector.reduce(result(daily_url(day), read("daily_2026-09-28_E.html")))
    out = puc_docket_search(
        doc(daily_url(day), reduced.body), Rules(listings={}, known_organizations=[])
    )
    assert out.drafts == [] and out.records == 0


# --- water and sewer, on the owner's word of December 1, 2026 -----------------------------------

WATER_DAY = dt.date(2026, 9, 1)


def water_search(term: str) -> str:
    return docket_search_url(WATER_DAY, term, "W")


def test_a_water_filing_that_mentions_expedited_release_leads_to_a_water_docket_search():
    day = dt.date(2026, 11, 24)
    body = read("daily_2026-11-24_E.html")
    # A water list has the same layout. Make one row's description a water petition's words.
    water = re.sub(
        rb"(<td[^>]*>)([^<]*)(</td>\s*</tr>)",
        rb"\1Petition for streamlined expedited release\3",
        body,
        count=1,
    )
    collector = PucInterchange(today=day)
    follow = list(collector.follow(result(daily_url(day, "W"), water)))
    assert follow == [docket_search_url(day, "expedited release", "W")]
    # The same words in an electric list lead nowhere.
    assert "expedited" not in " ".join(collector.follow(result(daily_url(day), water)))


def test_county_phrase_is_the_last_in_county_phrase_of_a_case_style():
    assert county_phrase("PETITION OF X LLC TO AMEND Y'S CERTIFICATE IN WISE COUNTY") == (
        "WISE COUNTY"
    )
    assert (
        county_phrase(
            "PETITION OF WBW LLC TO AMEND THE BELL-MILAM-FALLS WATER SUPPLY CORPORATION'S "
            "CERTIFICATE IN WILLIAMSON COUNTY BY STREAMLINED EXPEDITED RELEASE"
        )
        == "WILLIAMSON COUNTY"
    )
    assert county_phrase("APPLICATION OF THE CITY OF BUDA IN HAYS AND TRAVIS COUNTIES") == (
        "HAYS AND TRAVIS COUNTIES"
    )


def test_a_routine_water_petition_makes_no_signal():
    """Most petitioners are homebuilders. The words of a petition are no reason by themselves."""
    rules = Rules(listings={}, known_organizations=[])
    for term, name in (
        ("expedited release", "water_dockets_expedited_release_2026-09-01_to_11-30.html"),
        ("decertif", "water_dockets_decertif_2026-09-01_to_11-30.html"),
    ):
        out = puc_docket_search(doc(water_search(term), read(name)), rules)
        assert out.drafts == []
        assert out.records > 0 and out.no_reason == out.records


def test_a_water_petition_by_a_listed_company_makes_a_docket_signal_in_its_county_only():
    from pipeline.signals import Listing

    listing = Listing("ANDIRON TX 3 LLC", "owner", "Example DC 1", "data center")
    rules = Rules(listings={"ANDIRON TX 3 LLC": [listing]}, known_organizations=[])
    out = puc_docket_search(
        doc(water_search("decertif"), read("water_dockets_decertif_2026-09-01_to_11-30.html")),
        rules,
    )
    (draft,) = out.drafts
    assert rules.counties["TX"].name(draft.county_fips) == "Wise"
    assert draft.signal_type == "commission_docket"
    assert draft.extracted["water"] is True
    assert draft.summary.endswith("It is a water service case.")


def test_a_water_petition_by_people_is_held_back():
    from pipeline.signals import Listing

    name = "JOHN Q. EXAMPLE AND THE ESTATE OF JANE EXAMPLE"
    rules = Rules(listings={name: [Listing(name, "owner", "x", "y")]}, known_organizations=[])
    out = puc_docket_search(
        doc(water_search("decertif"), read("water_dockets_decertif_2026-09-01_to_11-30.html")),
        rules,
    )
    assert out.drafts == [] and out.held_back == 1
