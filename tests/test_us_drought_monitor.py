"""Drought by county, read from two saved answers of the Drought Monitor's statistics service.

Both were asked for November 17 to December 1, 2026, and hold two weeks: November 17 and 24.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import httpx
import pytest

from collectors.base import Fetcher, FetchResult, LayoutChanged, LocalArchive
from collectors.us.drought_monitor import DroughtMonitor, parse, stats_url, worst_class
from pipeline.config import load_sources
from pipeline.store import MemorySink

from .helpers import CONTACT, FakeClock, Site

FIXTURES = Path(__file__).parent / "fixtures" / "us_drought_monitor"
TODAY = dt.date(2026, 12, 1)


def read(state: str) -> bytes:
    return (FIXTURES / f"{state}-2026-11-17-to-12-01.csv").read_bytes()


def test_the_addresses_ask_for_the_past_two_weeks_in_cumulative_percent():
    assert stats_url("TX", TODAY) == (
        "https://usdmdataservices.unl.edu/api/CountyStatistics/"
        "GetDroughtSeverityStatisticsByAreaPercent"
        "?aoi=TX&startdate=11/18/2026&enddate=12/1/2026&statisticsType=1"
    )
    assert DroughtMonitor(today=TODAY).urls() == [stats_url("TX", TODAY), stats_url("MI", TODAY)]


def test_only_the_newest_week_is_kept():
    kept = parse(read("TX"), "TX")
    assert kept["map_date"] == "2026-11-24"
    assert (kept["valid_start"], kept["valid_end"]) == ("2026-11-24", "2026-11-30")
    assert len(kept["counties"]) == 254
    assert len(parse(read("MI"), "MI")["counties"]) == 83


def test_each_county_gives_its_share_in_each_class():
    tarrant = next(c for c in parse(read("TX"), "TX")["counties"] if c["fips"] == "48439")
    assert tarrant == {
        "fips": "48439",
        "none": 0.01,
        "d0": 99.99,
        "d1": 32.02,
        "d2": 0.0,
        "d3": 0.0,
        "d4": 0.0,
    }


def test_the_worst_class_is_the_worst_covering_half_the_county():
    assert worst_class({"d0": 99.99, "d1": 32.02, "d2": 0, "d3": 0, "d4": 0}) == "D0"
    assert worst_class({"d0": 100, "d1": 100, "d2": 100, "d3": 52.44, "d4": 0}) == "D3"
    assert worst_class({"d0": 10, "d1": 0, "d2": 0, "d3": 0, "d4": 0}) is None


def test_a_table_for_another_state_is_refused():
    with pytest.raises(LayoutChanged, match="asked for MI"):
        parse(read("TX"), "MI")


@pytest.mark.parametrize(
    ("old", "new", "why"),
    [
        (b"MapDate,FIPS", b"Date,FIPS", "columns"),
        (b",100.00,39.39,", b",100.00,n/a,", "not a number"),
        (b"2026-11-30,1", b"2026-11-30,2", "cumulative"),
    ],
)
def test_a_changed_table_stops_the_parser(old, new, why):
    with pytest.raises(LayoutChanged, match=why):
        parse(read("TX").replace(old, new, 1), "TX")


def test_the_same_week_read_on_another_day_is_the_same_copy():
    collector = DroughtMonitor(today=TODAY)

    def result(url: str) -> FetchResult:
        return FetchResult(url, url, 200, "text/csv", None, None, read("TX"), dt.datetime.now())

    assert collector.content_key(result(stats_url("TX", TODAY))) == collector.content_key(
        result(stats_url("TX", TODAY + dt.timedelta(days=1)))
    )


def test_a_run_makes_two_calls_slowly_and_never_touches_the_map_files(tmp_path):
    def csv_answer(state: str):
        return httpx.Response(
            200, content=read(state), headers={"Content-Type": "text/csv; charset=utf-8"}
        )

    web = Site(
        {stats_url("TX", TODAY): csv_answer("TX"), stats_url("MI", TODAY): csv_answer("MI")},
        robots=404,  # the service host publishes no robots file
    )
    clock = FakeClock()
    sink = MemorySink()
    src = next(s for s in load_sources().sources if s.id == "us_drought_monitor")
    assert src.may_fetch_automatically
    with Fetcher(
        src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
    ) as fetcher:
        summary = DroughtMonitor(today=TODAY).run(
            source=src, fetcher=fetcher, store=LocalArchive(tmp_path), sink=sink, runner="test"
        )
    assert summary.status == "ok", summary.error
    assert summary.documents_new == 2
    assert all(pause >= 5 for pause in clock.sleeps)
    assert all("droughtmonitor.unl.edu" not in u for u in web.urls())
