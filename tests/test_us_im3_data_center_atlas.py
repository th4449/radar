"""The IM3 atlas's existing data centers, read from files cut from the real ones.

The fixtures hold rows copied from the two files the atlas's site served on December 5, 2026:
im3_datacenter_centroids.geojson (SHA-256
b55d72a8a5887a2d1d0390894eced810f06b789ecc2a5652b4675c82a2bfd28c) and
im3_datacenter_footprints.geojson (SHA-256
68dd8aa5bf025bc75338607d0056ed6624a325bb33b8308662d1f9faa5945d6f). Each cut keeps 26 rows in
Texas, Virginia and Michigan and 4 or 5 in other states. The rows come from OpenStreetMap and
stay under the Open Database License. See tests/fixtures/us_im3_data_center_atlas/README.md.
"""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from collectors.base import Fetcher, LayoutChanged, LocalArchive
from collectors.us.im3_data_center_atlas import (
    CENTROIDS,
    FOOTPRINTS,
    REVIEWED_OPERATORS,
    Im3DataCenterAtlas,
    read_centroids,
    read_footprints,
)
from pipeline.config import load_sources
from pipeline.store import MemorySink

from .helpers import CONTACT, FakeClock, Site

FIXTURES = Path(__file__).parent / "fixtures" / "us_im3_data_center_atlas"


def read(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def places() -> list[dict]:
    return read_centroids(read("centroids-cut.geojson"))["places"]


def outlines() -> list[dict]:
    return read_footprints(read("footprints-cut.geojson"))["outlines"]


def test_only_texas_virginia_and_michigan_are_kept():
    assert {p["state"] for p in places()} == {"TX", "VA", "MI"}
    assert {o["state"] for o in outlines()} == {"TX", "VA", "MI"}
    assert len(places()) == 27
    whole = json.loads(read("centroids-cut.geojson"))["features"]
    assert len(whole) == 31  # the rest are in the District, Ohio and Georgia


def test_a_place_keeps_what_the_atlas_says_and_where_it_is():
    microsoft = next(p for p in places() if p["name"] == "Microsoft Data Center 1")
    assert microsoft == {
        "state": "VA",
        "county": "Prince William County",
        "name": "Microsoft Data Center 1",
        "operator": "Microsoft",
        "sqft": 248706,
        "kind": "building",
        "lon": microsoft["lon"],
        "lat": microsoft["lat"],
    }
    assert -77.75 < microsoft["lon"] < -77.2 and 38.45 < microsoft["lat"] < 39.0
    assert {p["kind"] for p in places()} == {"point", "building", "campus"}
    # A row the atlas holds with no name and no operator is still a place.
    bare = next(p for p in places() if p["state"] == "MI" and p["kind"] == "point")
    assert bare["name"] is None and bare["operator"] is None and bare["sqft"] is None


def test_outlines_are_buildings_and_campuses_and_never_bare_points():
    kept = outlines()
    assert {o["kind"] for o in kept} == {"building", "campus"}
    assert {o["type"] for o in kept} == {"Polygon", "MultiPolygon"}
    assert len(kept) == 22  # the five rows held only as points have no outline
    verisign = next(o for o in kept if o["name"] == "VeriSign Incorporated")
    ring = verisign["coordinates"][0]
    assert ring[0] == ring[-1] and len(ring) >= 4
    assert all(len(str(abs(x)).split(".")[1]) <= 5 for x, _ in ring)  # about a meter
    # An outline carries what its point carries, so a click on either tells the same.
    microsoft = next(o for o in kept if o["name"] == "Microsoft Data Center 1")
    assert (microsoft["operator"], microsoft["county"], microsoft["sqft"]) == (
        "Microsoft",
        "Prince William County",
        248706,
    )


def test_an_operator_nobody_has_read_is_left_out_and_a_facility_keeps_the_atlas_name():
    """OpenStreetMap's operator field can hold a person. Only an operator a person has read is
    shown. A facility shows the name the atlas's own map shows, on the owner's word of
    December 5, 2026."""
    cut = json.loads(read("centroids-cut.geojson"))
    row = next(f for f in cut["features"] if f["properties"]["name"] == "Equinix Infomart")
    row["properties"]["operator"] = "John Q. Smith"
    kept = read_centroids(json.dumps(cut).encode())["places"]
    infomart = next(p for p in kept if p["name"] == "Equinix Infomart")
    assert infomart["operator"] is None and infomart["kind"] == "building"
    assert all(p["operator"] in REVIEWED_OPERATORS for p in kept if p["operator"])
    # Every name the atlas gives in the three states is kept, with its spaces tidied.
    given = {
        " ".join(f["properties"]["name"].split())
        for f in cut["features"]
        if f["properties"]["state_abb"] in ("TX", "VA", "MI") and f["properties"]["name"]
    }
    assert {p["name"] for p in kept if p["name"]} == given
    assert {"VIRTBIZ", "VeriSign Incorporated", "Amazon IAD-10", "DataBank"} <= given


@pytest.mark.parametrize(
    ("change", "says"),
    [
        (lambda f: f["properties"].pop("operator"), "lacks the field"),
        (lambda f: f["properties"].update(type="substation"), "unknown type"),
        (lambda f: f["properties"].update(sqft="large"), "not a number"),
        (lambda f: f["geometry"].update(coordinates=["west", "north"]), "not a number"),
    ],
)
def test_a_file_laid_out_another_way_stops_the_reader(change, says):
    cut = json.loads(read("centroids-cut.geojson"))
    change(next(f for f in cut["features"] if f["properties"]["state_abb"] == "VA"))
    with pytest.raises(LayoutChanged, match=says):
        read_centroids(json.dumps(cut).encode())


def test_a_file_that_is_not_the_atlas_stops_the_reader():
    with pytest.raises(LayoutChanged, match="not JSON"):
        read_centroids(b"<html>Site not found</html>")
    with pytest.raises(LayoutChanged, match="no features"):
        read_footprints(b'{"type": "FeatureCollection", "features": []}')


def test_a_file_missing_a_whole_state_stops_the_reader():
    cut = json.loads(read("centroids-cut.geojson"))
    cut["features"] = [f for f in cut["features"] if f["properties"]["state_abb"] != "MI"]
    with pytest.raises(LayoutChanged, match="no data centers in MI"):
        read_centroids(json.dumps(cut).encode())


def test_a_run_reads_two_files_and_stores_the_three_states_with_the_license(tmp_path):
    files = {CENTROIDS: read("centroids-cut.geojson"), FOOTPRINTS: read("footprints-cut.geojson")}
    web = Site(
        {
            url: httpx.Response(
                200,
                content=body,
                headers={
                    "Content-Type": "application/geo+json",
                    "Last-Modified": "Sat, 14 Nov 2026 00:00:35 GMT",
                },
            )
            for url, body in files.items()
        },
        robots=None,  # the host publishes no robots file
    )
    clock = FakeClock()
    sink = MemorySink()
    # The source is switched off in config. The test runs it as it will be once switched on.
    off = next(s for s in load_sources().sources if s.id == "us_im3_data_center_atlas")
    assert not off.may_fetch_automatically and off.layer == "context"
    src = off.model_copy(update={"method": "http"})
    with Fetcher(
        src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
    ) as fetcher:
        summary = Im3DataCenterAtlas().run(
            source=src, fetcher=fetcher, store=LocalArchive(tmp_path), sink=sink, runner="test"
        )
    assert summary.status == "ok", summary.error
    assert web.page_urls() == [CENTROIDS, FOOTPRINTS]
    assert all("/projected/" not in url for url in web.urls())  # the model's 2035 files
    assert all(pause >= 5 for pause in clock.sleeps)
    stored = {d.url: d for d in sink.documents.values()}
    for url, body in files.items():
        kept = stored[url]
        assert kept.raw_meta["original_kept"] is False
        assert kept.raw_meta["original_bytes"] == len(body)
        assert kept.raw_meta["license"] == "Open Database License (ODbL) 1.0"
        assert kept.raw_meta["file_last_modified"] == "Sat, 14 Nov 2026 00:00:35 GMT"
    assert stored[CENTROIDS].raw_meta["rows"] == 27
    assert stored[FOOTPRINTS].raw_meta["rows"] == 22
    body = json.loads((tmp_path / stored[CENTROIDS].storage_path).read_bytes())
    assert len(body["places"]) == 27


def test_the_source_is_switched_off_until_the_owner_says_so():
    """Built on December 5, 2026. No schedule, no workflow file and no place in the runner
    until the owner switches it on."""
    from collectors import run as runner

    src = load_sources().by_id("us_im3_data_center_atlas")
    assert src.method == "manual" and src.intended_method == "http"
    assert "us_im3_data_center_atlas" not in runner.REGISTRY
    workflows = Path(__file__).parents[1] / ".github" / "workflows"
    assert not (workflows / "collect-us-im3-data-center-atlas.yml").exists()
