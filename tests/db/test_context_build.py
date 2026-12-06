"""pipeline/context.py builds each set from the newest stored copies, read from saved fixtures."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from pathlib import Path

import psycopg
import pytest

from collectors.base import LayoutChanged, LocalArchive, sha256_hex
from collectors.tx.comptroller_jeti import AGREEMENTS, detail_url, parse_detail
from collectors.us import im3_atlas_tiles as tiles
from collectors.us import im3_data_center_atlas as im3
from collectors.us.drought_monitor import stats_url
from collectors.us.eia_power_plants import read_workbook
from pipeline import context

from .conftest import as_anon

pytestmark = pytest.mark.db

FIXTURES = Path(__file__).parents[1] / "fixtures"
WORKBOOK = "https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx"


def source(conn: psycopg.Connection, slug: str) -> int:
    row = conn.execute("select id from public.sources where slug = %s", [slug]).fetchone()
    if row:
        return row[0]
    return conn.execute(
        """insert into public.sources (slug, state, name, url, method, cadence, robots_status)
           values (%s, 'US', %s, 'https://example.gov', 'manual', 'monthly', 'not_checked')
           returning id""",
        [slug, slug],
    ).fetchone()[0]


def store_copy(conn, archive, slug: str, url: str, body: bytes, when: str, meta=None) -> int:
    digest = sha256_hex(body)
    path = archive.put(digest, body, "bin")
    return conn.execute(
        """insert into public.documents (source_id, url, retrieved_at, sha256, storage_path, text,
                                         raw_meta)
           values (%s, %s, %s, %s, %s, '', %s::jsonb) returning id""",
        [source(conn, slug), url, when, digest, path, json.dumps(meta or {})],
    ).fetchone()[0]


def test_power_plants_come_from_the_newest_stored_month(db, tmp_path):
    archive = LocalArchive(tmp_path)
    kept = read_workbook((FIXTURES / "us_eia_power_plants/october_generator2026-cut.xlsx")
                         .read_bytes(), WORKBOOK)  # fmt: skip
    older = dict(kept, data_month="September 2026", plants=kept["plants"][:1])
    url_sep = WORKBOOK.replace("october", "september")
    store_copy(db, archive, "us_eia_power_plants", url_sep, json.dumps(older).encode(),
               "2026-10-27T09:10:00Z")  # fmt: skip
    doc = store_copy(db, archive, "us_eia_power_plants", WORKBOOK, json.dumps(kept).encode(),
                     "2026-11-27T09:10:00Z", {"original_sha256": "b" * 64})  # fmt: skip
    built = context.power_plants(db, archive)
    assert built["data_month"] == "October 2026"
    assert len(built["plants"]) == 5
    assert built["credit"].endswith("Form EIA-860M (October 2026).")
    assert built["sources"][0]["document_id"] == doc
    assert built["sources"][0]["original_sha256"] == "b" * 64


def test_drought_keeps_each_states_newest_week_with_the_worst_class(db, tmp_path):
    archive = LocalArchive(tmp_path)
    day = dt.date(2026, 12, 1)
    for state in ("TX", "MI"):
        body = (FIXTURES / f"us_drought_monitor/{state}-2026-11-17-to-12-01.csv").read_bytes()
        store_copy(db, archive, "us_drought_monitor", stats_url(state, day), body,
                   "2026-12-01T09:20:00Z")  # fmt: skip
    built = context.drought(db, archive)
    assert built["credit"] == "Data courtesy of NDMC."
    assert set(built["states"]) == {"MI", "TX"}
    tx = built["states"]["TX"]
    assert tx["map_date"] == "2026-11-24"
    tarrant = next(c for c in tx["counties"] if c["fips"] == "48439")
    assert tarrant["worst"] == "D0"
    assert len(built["sources"]) == 2


def test_tax_breaks_join_each_application_to_its_terms_and_county(db, tmp_path):
    archive = LocalArchive(tmp_path)
    jeti = FIXTURES / "tx_comptroller_jeti"
    store_copy(db, archive, "tx_comptroller_jeti", AGREEMENTS,
               (jeti / "current-agreements.html").read_bytes(), "2026-12-03T09:05:00Z")  # fmt: skip
    for n, name in ((1, "J0001.html"), (12, "J0012.html"), (50, "J0050.html"), (99, "J0099.html")):
        store_copy(db, archive, "tx_comptroller_jeti", detail_url(n), (jeti / name).read_bytes(),
                   "2026-12-03T09:06:00Z")  # fmt: skip
    built = context.tax_breaks(db, archive)
    apps = {a["number"]: a for a in built["applications"]}
    assert set(apps) == {"J0001", "J0012", "J0050"}  # the empty number is left out
    j1 = apps["J0001"]
    assert (j1["county_fips"], j1["county"]) == ("48201", "Harris")
    assert j1["agreement"]["investment"] == "$1.7 billion"
    assert j1["agreement"]["applicant"] == "Summit Next Gen, LLC"
    assert j1["agreement"]["investment_dollars"] == 1.7e9
    assert j1["first_posted"] == "2024-02-16"
    assert j1["page"] == detail_url(1)
    assert apps["J0012"]["agreement"]["jobs"] == "N/A"
    assert apps["J0050"]["agreement"] is None  # applied, nothing signed yet
    assert apps["J0050"]["county_fips"] == "48157"
    assert built["unmatched_districts"] == []
    assert len(built["sources"]) == 4  # the table and the three pages that hold an application


def test_update_writes_every_set_anyone_can_then_read(db, tmp_path):
    archive = LocalArchive(tmp_path)
    body = (FIXTURES / "us_drought_monitor/TX-2026-11-17-to-12-01.csv").read_bytes()
    store_copy(db, archive, "us_drought_monitor", stats_url("TX", dt.date(2026, 12, 1)), body,
               "2026-12-01T09:20:00Z")  # fmt: skip
    out = context.update(db, archive)
    assert out["drought"] == "built from 1 stored copies"
    assert out["power_plants"] == "no copy stored"
    with as_anon(db):
        got = db.execute("select public.context_set('drought')").fetchone()[0]
    assert got["states"]["TX"]["map_date"] == "2026-11-24"


def test_a_copy_that_cannot_be_read_leaves_the_set_as_it_was(db, tmp_path):
    archive = LocalArchive(tmp_path)
    store_copy(db, archive, "us_drought_monitor", stats_url("TX", dt.date(2026, 12, 1)),
               b"<html>maintenance</html>", "2026-12-01T09:20:00Z")  # fmt: skip
    out = context.update(db, archive)
    assert out["drought"].startswith("error:")
    assert db.execute("select count(*) from public.context_sets").fetchone()[0] == 0


def test_a_tax_break_page_never_names_its_held_documents_as_fetched():
    app = parse_detail((FIXTURES / "tx_comptroller_jeti/J0001.html").read_bytes())
    # The documents are linked for readers. The radar itself never fetches them.
    assert all(
        d["url"].startswith("https://assets.comptroller.texas.gov/") for d in app["documents"]
    )


# --- the lists from the method experiments ------------------------------------------------------


def test_new_companies_lists_only_those_that_may_belong_to_a_watched_county(db, tmp_path):
    from collectors.tx.franchise_taxpayers import query_url

    archive = LocalArchive(tmp_path)
    body = (FIXTURES / "tx_active_franchise_taxpayers/strong-terms-2026.json").read_bytes()
    # A copy read in January and one read today: the list covers from the first copy's window.
    store_copy(db, archive, "tx_active_franchise_taxpayers", query_url(dt.date(2026, 1, 15)),
               json.dumps(json.loads(body)).encode(), "2026-01-15T09:25:00Z")  # fmt: skip
    store_copy(db, archive, "tx_active_franchise_taxpayers", query_url(dt.date(2026, 12, 1)),
               body, "2026-12-01T09:25:00Z")  # fmt: skip
    built = context.new_companies(db, archive)
    assert built["since"] == "2025-12-16"
    names = {c["name"]: c for c in built["companies"]}
    assert "THREE FORKS DATA CENTER, LLC" in names
    assert names["DB DATA CENTER RED OAK 9, LLC"]["county"] == "Ellis"
    assert "PARKER COUNTY DATA CENTER WATCH, INC." not in names  # a group, not a project
    assert "TEXAS DATA CENTER ASSOCIATION" not in names
    assert built["total"] > len(built["companies"])
    assert all(c["url"].startswith("https://data.texas.gov/resource/9cir-efmm.json?")
               for c in built["companies"])  # fmt: skip


def test_one_weekly_copy_covers_thirty_days_not_a_year(db, tmp_path):
    from collectors.tx.franchise_taxpayers import query_url

    archive = LocalArchive(tmp_path)
    body = (FIXTURES / "tx_active_franchise_taxpayers/strong-terms-2026.json").read_bytes()
    store_copy(db, archive, "tx_active_franchise_taxpayers", query_url(dt.date(2026, 12, 1)),
               body, "2026-12-01T09:25:00Z")  # fmt: skip
    built = context.new_companies(db, archive)
    assert built["since"] == "2026-11-01"
    assert all(c["charter_date"] >= "2026-11-01" for c in built["companies"])


def test_lobby_clients_gives_names_dates_and_counts_never_lobbyists(db, tmp_path):
    from collectors.tx.ethics_lobby import list_url

    archive = LocalArchive(tmp_path)
    for year in (2025, 2026):
        body = (FIXTURES / f"tx_ethics_lobby/{year}LobbyGroupByClient-cut.xlsx").read_bytes()
        store_copy(db, archive, "tx_ethics_lobby", list_url(year), body, "2026-12-01T09:30:00Z")
    built = context.lobby_clients(db, archive)
    assert built["year"] == 2026
    by = {c["client"]: c for c in built["clients"]}
    prime = by["Prime Data Centers, LLC"]
    assert prime["group"] == "Data center operator or developer"
    assert prime["new_this_year"] is True
    assert prime["latest_start"] == "2026-11-10"
    skybox = next(c for name, c in by.items() if name.startswith("Skybox"))
    assert skybox["new_this_year"] is False  # on last year's list too
    assert not any(name.startswith("1-800") for name in by)
    assert "Lobbyist" not in json.dumps(built)
    assert len(built["sources"]) == 2


def test_water_releases_lists_company_petitions_in_watched_counties(db, tmp_path):
    from collectors.tx.puc_interchange import docket_search_url

    archive = LocalArchive(tmp_path)
    day = dt.date(2026, 9, 1)
    for term, name in (
        ("expedited release", "water_dockets_expedited_release_2026-09-01_to_11-30.html"),
        ("decertif", "water_dockets_decertif_2026-09-01_to_11-30.html"),
    ):
        store_copy(db, archive, "tx_puc_interchange", docket_search_url(day, term, "W"),
                   (FIXTURES / "tx_puc_interchange" / name).read_bytes(),
                   "2026-12-01T09:55:00Z")  # fmt: skip
    built = context.water_releases(db, archive)
    by = {p["docket"]: p for p in built["petitions"]}
    assert by["60337"]["petitioner"] == "ANDIRON TX 3 LLC"
    assert by["60337"]["counties"] == ["48497"]  # Wise
    assert "60320" in by  # Mustang Ridge LLC, Travis
    assert "59953" not in by  # Williamson is not watched, whatever the utility's name says
    assert "59264" not in by  # Brazoria, and a petition by people: never shown
    assert all(p["page"].endswith(p["docket"]) for p in built["petitions"])


def test_existing_data_centers_carry_their_license_and_the_copies_they_came_from(db, tmp_path):
    archive = LocalArchive(tmp_path)
    assert context.existing_data_centers(db, archive) is None
    folder = FIXTURES / "us_im3_data_center_atlas"
    places = im3.read_centroids((folder / "centroids-cut.geojson").read_bytes())
    outlines = im3.read_footprints((folder / "footprints-cut.geojson").read_bytes())
    slug = im3.Im3DataCenterAtlas.source_id
    meta = {"original_sha256": "b" * 64, "file_last_modified": "Sat, 14 Nov 2026 00:00:35 GMT"}

    first = store_copy(db, archive, slug, im3.CENTROIDS, json.dumps(places).encode(),
                       "2026-12-05T12:00:00+00:00", meta)  # fmt: skip
    built = context.existing_data_centers(db, archive)
    assert len(built["places"]) == 27 and built["outlines"] == []
    assert [s["document_id"] for s in built["sources"]] == [first]

    second = store_copy(db, archive, slug, im3.FOOTPRINTS, json.dumps(outlines).encode(),
                        "2026-12-05T12:00:10+00:00", meta)  # fmt: skip
    built = context.existing_data_centers(db, archive)
    assert len(built["outlines"]) == 22
    assert {s["document_id"] for s in built["sources"]} == {first, second}
    assert all(s["sha256"] and s["original_sha256"] == "b" * 64 for s in built["sources"])
    assert built["license"] == "Open Database License (ODbL) 1.0"
    assert "OpenStreetMap contributors" in built["credit"] and "IM3" in built["credit"]
    assert built["atlas"] == "https://immm-sfa.github.io/datacenter-atlas/"

    # Each data center has an address of its own, so a page can be about one of them. A
    # building's outline carries the address of its point. It comes from the kind and the
    # place, so the same file read again gives the same addresses.
    ids = [p["id"] for p in built["places"]]
    assert len(set(ids)) == 27 and all(re.fullmatch(r"[a-z]{2}-[0-9a-f]{10}", i) for i in ids)
    assert all(p["id"].startswith(p["state"].lower() + "-") for p in built["places"])
    by_id = {p["id"]: p for p in built["places"]}
    shared = [o for o in built["outlines"] if o["id"] in by_id]
    assert len(shared) >= 15
    for o in shared:
        p = by_id[o["id"]]
        assert (p["kind"], p["name"], p["operator"]) == (o["kind"], o["name"], o["operator"])
    assert len({o["id"] for o in built["outlines"]}) == 22
    assert [p["id"] for p in context.existing_data_centers(db, archive)["places"]] == ids

    out = context.update(db, archive)
    assert out["existing_data_centers"] == "built from 2 stored copies"
    with as_anon(db):
        got = db.execute("select public.context_set('existing_data_centers')").fetchone()[0]
    assert len(got["places"]) == 27 and got["license"].startswith("Open Database License")


TILE_FIXTURES = FIXTURES / "us_im3_atlas_tiles"
TILE_META = {"file_last_modified": "Sat, 14 Nov 2026 00:00:35 GMT"}
ONE_TILE_EACH = {"TX": (54, 100), "MI": (64, 89), "VA": (73, 98)}


def store_tiles(db, archive, source, prefix: str, states=ONE_TILE_EACH) -> dict[str, int]:
    return {
        state: store_copy(
            db, archive, source.source_id, tiles.tile_url(source.layer, x, y),
            (TILE_FIXTURES / f"{prefix}-8-{x}-{y}.pbf").read_bytes(),
            "2026-12-05T12:00:00+00:00", TILE_META,
        )
        for state, (x, y) in states.items()
    }  # fmt: skip


def _campus(county: str, ring: list) -> dict:
    return {
        "state": "TX",
        "county": county,
        "kind": "campus",
        "name": "Research Park Campus",
        "operator": "Microsoft",
        "sqft": 7241285,
        "coordinates": [ring],
    }


def test_a_campus_listed_under_two_counties_is_one_data_center():
    """The atlas lists a campus that crosses a county line once for each county, with the same
    outline. Found on the hosted data on December 6, 2026, at the Bexar and Medina county line.
    It has no point of its own. Both rows are one data center and take one address."""
    ring = [[-98.81, 29.41], [-98.80, 29.41], [-98.80, 29.42], [-98.81, 29.42], [-98.81, 29.41]]
    outlines = [_campus("Medina County", ring), _campus("Bexar County", ring)]
    context._address([], outlines)
    assert outlines[0]["id"] == outlines[1]["id"]
    assert outlines[0]["id"].startswith("tx-")


def test_two_different_outlines_at_one_place_still_stop_the_build():
    ring = [[-98.81, 29.41], [-98.80, 29.41], [-98.80, 29.42], [-98.81, 29.42], [-98.81, 29.41]]
    other = [[-98.81, 29.41], [-98.80, 29.42], [-98.81, 29.42], [-98.80, 29.41], [-98.81, 29.41]]
    with pytest.raises(LayoutChanged, match="share a kind and a place"):
        context._address([], [_campus("Medina County", ring), _campus("Bexar County", other)])
    renamed = {**_campus("Bexar County", ring), "name": "Another Campus"}
    with pytest.raises(LayoutChanged, match="share a kind and a place"):
        context._address([], [_campus("Medina County", ring), renamed])


def test_transmission_lines_are_built_a_state_at_a_time_from_the_stored_tiles(db, tmp_path):
    archive = LocalArchive(tmp_path)
    assert context.transmission_lines(db, archive) is None
    docs = store_tiles(db, archive, tiles.Im3TransmissionLines, "transmission")
    built = context.transmission_lines(db, archive)
    assert sorted(built["states"]) == ["MI", "TX", "VA"]
    assert len(built["states"]["TX"]["lines"]) == 19
    assert len(built["states"]["VA"]["lines"]) == 625
    volts, packed = built["states"]["TX"]["lines"][0]
    assert volts == 0  # a line the map gives no voltage sorts first, as 0
    assert len(packed) >= 4 and len(packed) % 2 == 0
    # A path is whole steps of the zoom 8 grid, starting inside its own tile.
    assert 54 * 4096 <= packed[0] <= 55 * 4096 and 100 * 4096 <= packed[1] <= 101 * 4096
    assert built["zoom"] == 8 and built["grid"] == 1_048_576
    assert built["license"] == "Open Database License (ODbL) 1.0"
    assert "OpenStreetMap contributors" in built["credit"] and "IM3" in built["credit"]
    assert {s["document_id"] for s in built["sources"]} == set(docs.values())
    assert all(s["sha256"] and s["file_last_modified"] for s in built["sources"])

    out = context.update(db, archive)
    assert out["transmission_lines"] == "built from 3 stored copies"
    with as_anon(db):
        got = db.execute("select public.context_part('transmission_lines', 'VA')").fetchone()[0]
    assert list(got["states"]) == ["VA"] and len(got["states"]["VA"]["lines"]) == 625
    assert got["license"].startswith("Open Database License")


def test_a_state_whose_tiles_hold_no_line_stops_the_build(db, tmp_path):
    """The tiles are stored and one state comes out empty: something in them changed. The
    set is left as it was and the run says why."""
    archive = LocalArchive(tmp_path)
    source = tiles.Im3TransmissionLines
    store_tiles(db, archive, source, "transmission", {"TX": (54, 100), "MI": (64, 89)})
    store_copy(db, archive, source.source_id, tiles.tile_url(source.layer, 73, 98), b"",
               "2026-12-05T12:00:00+00:00")  # fmt: skip
    out = context.update(db, archive)
    assert out["transmission_lines"] == "error: the stored tiles hold no transmission line in VA"
    with as_anon(db):
        assert db.execute("select public.context_set('transmission_lines')").fetchone()[0] is None


def test_water_service_areas_keep_each_suppliers_name_once_a_state(db, tmp_path, monkeypatch):
    archive = LocalArchive(tmp_path)
    assert context.water_service_areas(db, archive) is None
    store_tiles(db, archive, tiles.Im3WaterServiceAreas, "water")
    built = context.water_service_areas(db, archive)
    texas = built["states"]["TX"]
    assert "TEXLINE MUNICIPAL WATER SYSTEM" in texas["names"]
    assert texas["names"] == sorted(set(texas["names"]))
    assert len(texas["areas"]) == 5
    for name, rings in texas["areas"]:
        assert 0 <= name < len(texas["names"])
        assert rings and all(len(ring) >= 8 and len(ring) % 2 == 0 for ring in rings)
    assert built["mapped_year"] == 2017 and "Geological Survey" in built["credit"]
    # The Survey marks its release CC0. The set says so.
    assert built["license"].startswith("CC0 1.0") and "publicdomain/zero" in built["license_url"]

    # A name the radar holds back reaches no page. Its area is still drawn, without a name.
    digest = hashlib.sha256(b"TEXLINE MUNICIPAL WATER SYSTEM").hexdigest()
    monkeypatch.setattr(tiles, "HELD_NAMES", frozenset({digest}))
    held = context.water_service_areas(db, archive)["states"]["TX"]
    assert "TEXLINE MUNICIPAL WATER SYSTEM" not in held["names"]
    assert len(held["areas"]) == 5 and [a[0] for a in held["areas"]].count(-1) >= 1
    monkeypatch.undo()

    out = context.update(db, archive)
    assert out["water_service_areas"] == "built from 3 stored copies"
    with as_anon(db):
        got = db.execute("select public.context_part('water_service_areas', 'TX')").fetchone()[0]
    assert got["states"]["TX"]["names"] == texas["names"]
