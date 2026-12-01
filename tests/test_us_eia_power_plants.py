"""EIA's monthly generator inventory, read from a saved page and a workbook cut from the real one.

The fixture workbook holds rows copied from october_generator2026.xlsx (SHA-256
18b37ac0aeb9e78da6fb0733dc857df2ed5c8f33dc506872fac7cdd61ab98a2c): a Texas plant with operating
and planned units, a Michigan plant with two units, an Alaska plant, two Texas planned units, a
Michigan planned unit and a New York planned unit. The reader was also run by hand on the whole
workbook. It gave the counts in docs/sources/us_eia_power_plants.md.
"""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from collectors.base import Fetcher, LayoutChanged, LocalArchive
from collectors.us.eia_power_plants import PAGE, EiaPowerPlants, newest_file, read_workbook
from collectors.xlsx import make_workbook, sheet_rows
from pipeline.config import load_sources
from pipeline.store import MemorySink

from .helpers import CONTACT, FakeClock, Site

FIXTURES = Path(__file__).parent / "fixtures" / "us_eia_power_plants"
WORKBOOK = "https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx"


def read(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def plants() -> list[dict]:
    return read_workbook(read("october_generator2026-cut.xlsx"), WORKBOOK)["plants"]


def test_the_newest_real_workbook_is_taken_not_the_links_in_a_comment():
    assert newest_file(read("eia860m.html")) == WORKBOOK


def test_a_page_with_no_workbook_link_stops_the_run():
    with pytest.raises(LayoutChanged, match="no monthly workbook"):
        newest_file(b"<html><body>Maintenance</body></html>")


def test_only_texas_and_michigan_are_kept():
    assert {p["state"] for p in plants()} == {"TX", "MI"}


def test_units_roll_up_to_one_row_per_plant_and_status():
    am = [p for p in plants() if p["plant_id"] == 58151]
    assert [p["status"] for p in am] == ["operating", "planned"]
    operating = am[0]
    assert operating["name"] == "Central Utility Plant - Texas A&M"
    assert operating["county"] == "Brazos"
    assert operating["technology"] == "Natural Gas Fired Combined Cycle"
    assert (operating["lat"], operating["lon"]) == (30.6178, -96.3433)
    assert "year" not in operating and "stage" not in operating


def test_a_planned_plant_gives_its_year_and_stage_in_plain_words():
    bess = next(p for p in plants() if p["plant_id"] == 70604)
    assert bess["year"] == 2026
    assert bess["stage"] == "built, not yet running"


def test_the_month_comes_from_the_sheet_titles():
    kept = read_workbook(read("october_generator2026-cut.xlsx"), WORKBOOK)
    assert kept["data_month"] == "October 2026"
    assert kept["workbook"] == WORKBOOK


def test_a_missing_column_stops_the_reader():
    rows = list(sheet_rows(read("october_generator2026-cut.xlsx"), "Operating"))
    rows[2] = ["Latitude (deg)" if c == "Latitude" else c for c in rows[2]]
    planned = list(sheet_rows(read("october_generator2026-cut.xlsx"), "Planned"))
    body = make_workbook({"Operating": rows, "Planned": planned})
    with pytest.raises(LayoutChanged, match="Latitude"):
        read_workbook(body, WORKBOOK)


def test_a_workbook_that_is_not_one_stops_the_reader():
    with pytest.raises(LayoutChanged, match="could not be read"):
        read_workbook(b"<html>not a workbook</html>", WORKBOOK)


def test_a_run_stores_the_plants_not_the_workbook(tmp_path):
    workbook = read("october_generator2026-cut.xlsx")
    web = Site(
        {
            PAGE: httpx.Response(
                200, content=read("eia860m.html"), headers={"Content-Type": "text/html"}
            ),
            WORKBOOK: httpx.Response(
                200,
                content=workbook,
                headers={
                    "Content-Type": "application/vnd.openxmlformats-officedocument"
                    ".spreadsheetml.sheet"
                },
            ),
        },
        robots="User-agent: *\nAllow: /\nDisallow: /archive/\n",
    )
    clock = FakeClock()
    sink = MemorySink()
    src = next(s for s in load_sources().sources if s.id == "us_eia_power_plants")
    assert src.may_fetch_automatically
    with Fetcher(
        src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
    ) as fetcher:
        summary = EiaPowerPlants().run(
            source=src, fetcher=fetcher, store=LocalArchive(tmp_path), sink=sink, runner="test"
        )
    assert summary.status == "ok", summary.error
    assert web.page_urls() == [PAGE, WORKBOOK]
    assert all(pause >= 5 for pause in clock.sleeps)
    stored = {d.url: d for d in sink.documents.values()}
    kept = stored[WORKBOOK]
    assert kept.raw_meta["original_kept"] is False
    assert kept.raw_meta["original_bytes"] == len(workbook)
    assert kept.raw_meta["data_month"] == "October 2026"
    body = json.loads((tmp_path / kept.storage_path).read_bytes())
    assert len(body["plants"]) == 5
