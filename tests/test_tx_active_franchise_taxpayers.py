"""New Texas companies with data center names, from a saved answer of the open data API.

The fixture is the experiment's real answer of December 1, 2026, cut to rows with a strong term.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from collectors.base import Fetcher, LayoutChanged, LocalArchive
from collectors.tx.franchise_taxpayers import FranchiseTaxpayers, parse, query_url, strong_term
from pipeline.config import load_sources
from pipeline.context import company_tie
from pipeline.store import MemorySink

from .helpers import CONTACT, FakeClock, Site

FIXTURE = Path(__file__).parent / "fixtures/tx_active_franchise_taxpayers/strong-terms-2026.json"


def test_the_query_asks_for_the_last_thirty_days_and_strong_terms_only():
    q = parse_qs(urlsplit(query_url(dt.date(2026, 12, 1))).query)
    where = q["$where"][0]
    assert where.startswith("sos_charter_date >= '2026-11-01T00:00:00'")
    assert "'%DATA CENTER%'" in where and "'%POWERED LAND%'" in where
    assert "'%DIGITAL%'" not in where  # "digital" alone brings marketing firms
    assert "'%HPC%'" not in where


def test_each_row_is_read_with_its_term_and_charter_date():
    rows = parse(FIXTURE.read_bytes())
    assert len(rows) == 117
    three = next(r for r in rows if r["name"] == "THREE FORKS DATA CENTER, LLC")
    assert three == {
        "number": "32106596581",
        "name": "THREE FORKS DATA CENTER, LLC",
        "city": "Weatherford",
        "state": "TX",
        "county_code": "184",
        "form": "CL",
        "charter_date": "2026-06-16",
        "term": "data center",
    }


def test_strong_terms_are_found_and_digital_alone_is_not():
    assert strong_term("Lubbock Digital Infrastructure LLC") == "DIGITAL INFRASTRUCTURE"
    assert strong_term("Eve Digital Labs LLC") is None


def test_a_row_without_its_term_or_number_stops_the_parser():
    with pytest.raises(LayoutChanged, match="no term"):
        parse(json.dumps([{"taxpayer_number": "1", "taxpayer_name": "Acme LLC"}]).encode())
    with pytest.raises(LayoutChanged, match="no taxpayer number"):
        parse(json.dumps([{"taxpayer_name": "Acme Data Center LLC"}]).encode())
    with pytest.raises(LayoutChanged, match="not JSON"):
        parse(b"<html>")


@pytest.mark.parametrize(
    ("name", "code", "county", "how"),
    [
        ("DB DATA CENTER RED OAK 9, LLC", "57", "Ellis", "name"),  # mails from Dallas
        ("NEXUS DATA CENTER HUBBARD CFCO LLC", "227", "Hill", "name"),
        ("THREE FORKS DATA CENTER, LLC", "184", "Parker", "mailing"),  # rural mailing county
        ("LUBBOCK DIGITAL INFRASTRUCTURE LLC", None, "Lubbock", "name"),
    ],
)
def test_a_company_ties_to_a_watched_county_by_name_or_rural_address(name, code, county, how):
    tie = company_tie(name, code)
    assert (tie["county"], tie["how"]) == (county, how)


def test_an_austin_or_houston_address_ties_nothing_and_a_surname_town_is_ignored():
    assert company_tie("ALIGNED DATA CENTER SERVICES, LLC", "227") is None  # Travis
    assert company_tie("AMP DATA CENTERS, LLC", "101") is None  # Harris
    assert company_tie("MORGAN DATA CENTER LLC", "57") is None  # Morgan is also a surname
    assert company_tie("TAYLOR TECHNOLOGY CAMPUS LLC", "227") is None  # no "County"


def test_a_run_makes_one_slow_request_with_the_radars_agent(tmp_path):
    today = dt.date(2026, 12, 1)
    web = Site(
        {query_url(today): httpx.Response(200, content=FIXTURE.read_bytes())},
        robots="User-agent: *\nCrawl-delay: 1\nDisallow: /browse?\n",
    )
    src = next(s for s in load_sources().sources if s.id == "tx_active_franchise_taxpayers")
    assert src.may_fetch_automatically
    clock, sink = FakeClock(), MemorySink()
    with Fetcher(
        src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
    ) as f:
        summary = FranchiseTaxpayers(today=today).run(
            source=src, fetcher=f, store=LocalArchive(tmp_path), sink=sink, runner="test"
        )
    assert summary.status == "ok", summary.error
    assert web.page_urls() == [query_url(today)]
    assert CONTACT in web.requests[-1].headers["user-agent"]
