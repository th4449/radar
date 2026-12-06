"""The IM3 atlas's transmission lines and water service areas, read from its real map tiles.

The fixtures are tiles and tile set descriptions as the atlas's site served them on December 5
and 6, 2026, whole and unchanged. See tests/fixtures/us_im3_atlas_tiles/README.md for each
one's address, size and hash. Transmission lines come from OpenStreetMap and stay under the
Open Database License. Water service areas are a U.S. Geological Survey data release.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import httpx
import pytest

from collectors import mvt
from collectors.base import Fetcher, LayoutChanged, LocalArchive
from collectors.us.im3_atlas_tiles import (
    EXTENT,
    GRID,
    TILES,
    ZOOM,
    Im3TransmissionLines,
    Im3WaterServiceAreas,
    check_metadata,
    clip_line,
    clip_ring,
    metadata_url,
    pack,
    read_areas,
    read_lines,
    tile_of,
    tile_url,
)
from pipeline.config import load_sources
from pipeline.store import MemorySink

from .helpers import CONTACT, FakeClock, Site

ROOT = Path(__file__).parents[1]
FIXTURES = Path(__file__).parent / "fixtures" / "us_im3_atlas_tiles"

# One real tile for each state, by layer: (column, row) -> file.
LINE_TILES = {(54, 100): "TX", (64, 89): "MI", (73, 98): "VA"}
AREA_TILES = {(54, 100): "TX", (64, 89): "MI", (73, 98): "VA"}


def read(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def line_tile(x: int, y: int) -> bytes:
    return read(f"transmission-{ZOOM}-{x}-{y}.pbf")


def area_tile(x: int, y: int) -> bytes:
    return read(f"water-{ZOOM}-{x}-{y}.pbf")


def inside_tile(points, x: int, y: int) -> bool:
    return all(
        x * EXTENT <= px <= (x + 1) * EXTENT and y * EXTENT <= py <= (y + 1) * EXTENT
        for px, py in points
    )


# --- which tiles ---------------------------------------------------------------------------------


def _touching(features: list[dict]) -> dict[str, set[tuple[int, int]]]:
    """The zoom 8 tiles each state's counties touch: every tile a county's edge passes
    through, and every tile whose middle lies inside a county."""
    n = 2**ZOOM

    def tile(lon: float, lat: float) -> tuple[int, int]:
        y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
        return int((lon + 180) / 360 * n), int(y)

    def middle(x: int, y: int) -> tuple[float, float]:
        lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + 0.5) / n))))
        return (x + 0.5) / n * 360 - 180, lat

    def holds(lon: float, lat: float, rings: list) -> bool:
        found = False
        for ring in rings:
            for i in range(len(ring)):
                (x1, y1), (x2, y2) = ring[i], ring[i - 1]
                if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
                    found = not found
        return found

    out: dict[str, set[tuple[int, int]]] = {}
    for feature in features:
        tiles = out.setdefault(feature["properties"]["state"], set())
        shape = feature["geometry"]
        polygons = (
            shape["coordinates"] if shape["type"] == "MultiPolygon" else [shape["coordinates"]]
        )
        for rings in polygons:
            for ring in rings:
                for (x1, y1), (x2, y2) in zip(ring, ring[1:], strict=False):
                    steps = max(1, int(max(abs(x2 - x1), abs(y2 - y1)) / 0.05))
                    for k in range(steps + 1):
                        tiles.add(tile(x1 + k / steps * (x2 - x1), y1 + k / steps * (y2 - y1)))
            xs = [p[0] for ring in rings for p in ring]
            ys = [p[1] for ring in rings for p in ring]
            (x0, y1_), (x1_, y0) = tile(min(xs), min(ys)), tile(max(xs), max(ys))
            tiles |= {
                (x, y)
                for x in range(x0, x1_ + 1)
                for y in range(y0, y1_ + 1)
                if holds(*middle(x, y), rings)
            }
    return out


def test_the_tiles_read_are_the_ones_that_touch_a_county_on_the_sites_map():
    counties = json.loads((ROOT / "web/public/geo/counties.json").read_text())["features"]
    touching = _touching(counties)
    assert {state: set(tiles) for state, tiles in TILES.items()} == touching
    assert sum(len(tiles) for tiles in TILES.values()) == 91
    assert GRID == 2**ZOOM * EXTENT == 1_048_576


def test_a_tiles_address_gives_its_column_and_row():
    url = tile_url("transmission", 73, 98)
    assert url == "https://immm-sfa.github.io/datacenter-atlas/tiles/transmission/8/73/98.pbf"
    assert tile_of(url) == (73, 98)
    assert tile_of(metadata_url("transmission")) is None
    assert tile_of(url.replace("/8/", "/9/")) is None  # another zoom is not one of ours


# --- cutting to the tile ------------------------------------------------------------------------


def test_a_line_is_cut_where_it_leaves_the_tile():
    assert clip_line([(-100.0, 10.0), (200.0, 10.0)]) == [[(0, 10), (200, 10)]]
    assert clip_line([(10.0, 10.0), (20.0, 30.0)]) == [[(10, 10), (20, 30)]]
    assert clip_line([(-50.0, 10.0), (-10.0, 400.0)]) == []


def test_a_line_that_leaves_and_comes_back_is_two_pieces():
    out = clip_line([(100.0, 100.0), (-100.0, 100.0), (-100.0, 300.0), (100.0, 300.0)])
    assert out == [[(100, 100), (0, 100)], [(0, 300), (100, 300)]]


def test_a_line_across_a_corner_keeps_only_what_is_inside():
    far = float(EXTENT)
    out = clip_line([(far - 100, far + 50), (far + 50, far - 100)])
    assert out == [[(far - 50, far), (far, far - 50)]]


def test_a_ring_is_cut_to_the_tile_and_stays_closed():
    ring = [(-100.0, 100.0), (200.0, 100.0), (200.0, 300.0), (-100.0, 300.0), (-100.0, 100.0)]
    cut = clip_ring(ring)
    assert cut[0] == cut[-1]
    assert set(cut) == {(0, 100), (200, 100), (200, 300), (0, 300)}
    outside = [(-300.0, 0.0), (-200.0, 0.0), (-200.0, 50.0), (-300.0, 0.0)]
    assert clip_ring(outside) is None
    sliver = [(0.0, 10.0), (0.0, 400.0), (-50.0, 400.0), (-50.0, 10.0), (0.0, 10.0)]
    assert clip_ring(sliver) is None  # only its edge touches the tile: no area is left


def test_a_path_is_packed_as_its_first_point_and_then_each_step():
    assert pack([(10, 20), (13, 18), (13, 23)]) == [10, 20, 3, -2, 0, 5]


# --- reading real tiles -------------------------------------------------------------------------


def test_a_tile_of_lines_gives_each_line_its_voltage_and_stays_inside_the_tile():
    lines = read_lines(line_tile(54, 100), 54, 100)
    assert len(lines) == 19
    volts = [v for v, _path in lines]
    assert volts.count(230000) == 2 and volts.count(115000) == 6 and volts.count(69000) == 8
    assert volts.count(None) == 3  # the map gives these no voltage, and none is made up
    assert all(len(path) >= 2 and inside_tile(path, 54, 100) for _v, path in lines)


def test_the_margin_a_tile_carries_is_cut_away():
    features = [f for layer in mvt.decode(line_tile(73, 98)) for f in layer.features]
    raw = [p for f in features for path in f.paths for p in path]
    assert any(not (0 <= x <= EXTENT and 0 <= y <= EXTENT) for x, y in raw)
    lines = read_lines(line_tile(73, 98), 73, 98)
    assert len(lines) == 625
    assert all(inside_tile(path, 73, 98) for _v, path in lines)
    assert {v for v, _ in lines} >= {500000, 230000, 115000, None}


def test_a_tile_of_water_areas_gives_each_area_its_suppliers_name():
    areas = read_areas(area_tile(54, 100), 54, 100)
    names = [name for name, _rings in areas]
    assert "TEXLINE MUNICIPAL WATER SYSTEM" in names
    assert len(areas) == 5
    for _name, rings in areas:
        assert rings and all(ring[0] == ring[-1] and len(ring) >= 4 for ring in rings)
        assert all(inside_tile(ring, 54, 100) for ring in rings)
    assert sum(len(rings) - 1 for _name, rings in areas) == 4  # holes are kept with their area


def test_a_tile_holds_only_its_own_layer():
    assert read_areas(line_tile(54, 100), 54, 100) == []
    assert read_lines(area_tile(54, 100), 54, 100) == []
    assert read_lines(b"", 54, 100) == []  # an empty tile is an empty tile


def test_a_tile_that_is_cut_short_stops_the_reader():
    with pytest.raises(LayoutChanged):
        read_lines(line_tile(54, 100)[:-7], 54, 100)
    with pytest.raises(LayoutChanged):
        read_lines(b"<html>Not Found</html>", 54, 100)


# --- the tile set's own description -------------------------------------------------------------


def test_the_real_descriptions_say_what_the_reader_expects():
    check_metadata(read("transmission-metadata.json"), "transmission", "voltage")
    check_metadata(read("water-metadata.json"), "usgs_water_supply", "WSA_NAME")


def _strategies(meta: dict, **at_zoom_8) -> str:
    """The description's account of how each zoom was made, with zoom 8 changed."""
    made = json.loads(meta["strategies"])
    made[8] = {**made[8], **at_zoom_8}
    return json.dumps(made)


def test_nothing_was_merged_at_the_zoom_the_radar_reads():
    """The tile maker merges crowded lines at zooms 0 to 5, and a merged line carries one
    line's voltage for all of them. Zoom 8 holds each line as it is. Small shapes drawn as a
    dot are another matter and are allowed: the note says the smallest areas are lost."""
    for name in ("transmission-metadata.json", "water-metadata.json"):
        made = json.loads(json.loads(read(name))["strategies"])
        assert not [k for k in made[8] if k.startswith(("coalesced", "dropped"))]
    assert (
        "coalesced_as_needed"
        in json.loads(json.loads(read("transmission-metadata.json"))["strategies"])[5]
    )


@pytest.mark.parametrize(
    ("change", "says"),
    [
        (lambda m, inner: inner["vector_layers"][0]["fields"].pop("voltage"), "voltage"),
        (lambda m, inner: inner["vector_layers"][0].update(id="hifld"), "transmission"),
        (lambda m, inner: m.update(format="mvt"), "pbf"),
        (lambda m, inner: m.update(maxzoom=6), "zoom 8"),
        (lambda m, inner: m.update(tiles=["https://elsewhere.example/{z}/{x}/{y}.pbf"]), "address"),
        (lambda m, inner: m.pop("strategies"), "how zoom 8 was made"),
        (lambda m, inner: m.update(strategies=_strategies(m, coalesced_as_needed=12)), "merged"),
        (lambda m, inner: m.update(strategies=_strategies(m, dropped_as_needed=3)), "left out"),
    ],
)
def test_a_tile_set_made_another_way_stops_the_run(change, says):
    """The atlas's notes show it has also built these tiles from another publisher's lines.
    A set that no longer carries the field the reader knows may be that other set, under
    other terms, so the run stops for a person to look."""
    meta = json.loads(read("transmission-metadata.json"))
    inner = json.loads(meta["json"])
    change(meta, inner)
    meta["json"] = json.dumps(inner)
    with pytest.raises(LayoutChanged, match=says):
        check_metadata(json.dumps(meta).encode(), "transmission", "voltage")


def test_a_description_that_is_not_one_stops_the_run():
    with pytest.raises(LayoutChanged):
        check_metadata(b"<html>", "transmission", "voltage")


# --- a run --------------------------------------------------------------------------------------


def _run(tmp_path, collector, meta: str, files: dict[tuple[int, int], bytes]):
    routes = {
        metadata_url(collector.layer): httpx.Response(
            200, content=read(meta), headers={"Content-Type": "application/json"}
        )
    }
    for (x, y), body in files.items():
        routes[tile_url(collector.layer, x, y)] = httpx.Response(
            200,
            content=body,
            headers={
                "Content-Type": "application/octet-stream",
                "Last-Modified": "Sat, 14 Nov 2026 00:00:35 GMT",
            },
        )
    web = Site(routes, robots=None)  # the host publishes no robots file
    clock = FakeClock()
    sink = MemorySink()
    src = load_sources().by_id(collector.source_id)
    assert src.may_fetch_automatically and src.layer == "context"
    with Fetcher(
        src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
    ) as fetcher:
        summary = collector().run(
            source=src, fetcher=fetcher, store=LocalArchive(tmp_path), sink=sink, runner="test"
        )
    return summary, web, clock, sink


def test_a_run_reads_the_description_then_every_tile_and_keeps_each_as_served(tmp_path):
    files = {tile: line_tile(*tile) for tile in LINE_TILES}
    summary, web, clock, sink = _run(
        tmp_path, Im3TransmissionLines, "transmission-metadata.json", files
    )
    assert summary.status == "ok", summary.error
    asked = web.page_urls()
    assert asked[0] == metadata_url("transmission")
    assert len(asked) == 92 and len(set(asked)) == 92  # the description and 91 tiles, once each
    assert all("/projected/" not in url for url in web.urls())  # the model's 2035 files
    assert all("/tiles/transmission/" in url for url in asked)
    assert all(pause >= 5 for pause in clock.sleeps)
    # A tile the site does not serve is an empty tile: a note, not an error.
    assert summary.errors == 0 and len(summary.detail["dead_links"]) == 88
    stored = {d.url: d for d in sink.documents.values()}
    assert len(stored) == 4
    for tile, body in files.items():
        kept = stored[tile_url("transmission", *tile)]
        assert (tmp_path / kept.storage_path).read_bytes() == body  # the tile itself
        assert kept.raw_meta["license"] == "Open Database License (ODbL) 1.0"
        assert kept.raw_meta["file_last_modified"] == "Sat, 14 Nov 2026 00:00:35 GMT"


def test_a_run_of_water_areas_keeps_its_tiles_too(tmp_path):
    files = {tile: area_tile(*tile) for tile in AREA_TILES}
    summary, web, _clock, sink = _run(tmp_path, Im3WaterServiceAreas, "water-metadata.json", files)
    assert summary.status == "ok", summary.error
    assert all("/tiles/usgs_water_supply/" in url for url in web.page_urls())
    assert len(sink.documents) == 4
    assert all("Geological Survey" in d.raw_meta["license"] for d in sink.documents.values())


def test_a_tile_that_cannot_be_read_stops_the_run_and_is_kept_for_a_person(tmp_path):
    files = {(54, 100): line_tile(54, 100)[:-7]}
    summary, web, _clock, sink = _run(
        tmp_path, Im3TransmissionLines, "transmission-metadata.json", files
    )
    assert summary.status == "failed" and "8/54/100.pbf" in summary.error
    assert tile_url("transmission", 54, 100) in {d.url for d in sink.documents.values()}
    # Nothing after the broken tile is asked for.
    assert web.page_urls()[-1] == tile_url("transmission", 54, 100)


def test_a_description_that_changed_stops_the_run_before_any_tile(tmp_path, monkeypatch):
    meta = json.loads(read("transmission-metadata.json"))
    inner = json.loads(meta["json"])
    inner["vector_layers"][0]["fields"] = {"VOLT_CLASS": "String"}
    meta["json"] = json.dumps(inner)
    monkeypatch.setattr(
        "tests.test_us_im3_atlas_tiles.read", lambda name: json.dumps(meta).encode()
    )
    summary, web, _clock, _sink = _run(
        tmp_path, Im3TransmissionLines, "transmission-metadata.json", {}
    )
    assert summary.status == "failed" and "voltage" in summary.error
    assert web.page_urls() == [metadata_url("transmission")]


@pytest.mark.parametrize(
    ("collector", "cron"),
    [(Im3TransmissionLines, "40 8 20 * *"), (Im3WaterServiceAreas, "15 9 20 * *")],
)
def test_the_sources_run_once_a_month_since_the_owner_switched_them_on(collector, cron):
    """Built on December 5, 2026 and switched on the next day, on the owner's word to go
    live. The two read one host, so their schedules are 35 minutes apart. Both stay context."""
    from collectors import run as runner

    src = load_sources().by_id(collector.source_id)
    assert src.method == "http" and src.cadence == "monthly" and src.layer == "context"
    assert runner.REGISTRY[collector.source_id] is collector
    workflow = f"collect-{collector.source_id.replace('_', '-')}.yml"
    text = (ROOT / ".github" / "workflows" / workflow).read_text()
    assert f'cron: "{cron}"' in text and f"source_id: {collector.source_id}" in text
