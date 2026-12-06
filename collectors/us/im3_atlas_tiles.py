"""Transmission lines and water service areas, from the map tiles of the IM3 atlas.

The IM3 Open Source Data Center Atlas draws two layers of supporting infrastructure from map
tiles its own site serves: transmission lines, taken from OpenStreetMap, and the service areas
of public water suppliers, taken from a U.S. Geological Survey data release. The radar reads
the same tiles at zoom 8, the level the atlas's own map draws transmission lines from, and only
the tiles that touch a county the radar's map shows. See docs/sources/us_im3_transmission_lines.md
and docs/sources/us_im3_water_service_areas.md.

Both are context for the map. Neither is a public record of a project and neither makes a
signal: a power line or a water system that is there says nothing about a new data center.

Each tile is stored as it was served, with its address, retrieval time and hash. A tile the
atlas does not serve is an empty tile: no line and no service area lies in it. The run notes it
and goes on.

A zoom 8 tile is about 120 km wide and its grid has 4,096 steps, so a place read from one is
good to about 40 meters. Coordinates are kept as whole steps of that grid across the world,
which is exact and small. The site turns them back into longitude and latitude.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import ClassVar

from collectors import mvt
from collectors.base import Collector, FetchResult, LayoutChanged

SITE = "https://immm-sfa.github.io/datacenter-atlas/"
ZOOM = 8
EXTENT = 4096
GRID = (2**ZOOM) * EXTENT  # steps across the world at this zoom

# The zoom 8 tiles that touch a county on the radar's map, by column and row. Worked out from
# web/public/geo/counties.json, and a test holds the list to that file. Virginia is four tiles
# because the radar's Virginia is Loudoun and Prince William Counties.
TILES: dict[str, tuple[tuple[int, int], ...]] = {
    "MI": (
        (63, 90), (64, 88), (64, 89), (64, 90), (64, 91), (65, 88), (65, 89), (65, 90), (65, 91),
        (66, 90), (66, 91), (66, 92), (66, 93), (66, 94), (66, 95), (67, 90), (67, 91), (67, 92),
        (67, 93), (67, 94), (67, 95), (68, 90), (68, 91), (68, 92), (68, 93), (68, 94), (68, 95),
        (69, 93), (69, 94),
    ),
    "TX": (
        (52, 103), (52, 104), (53, 103), (53, 104), (53, 105), (53, 106), (54, 100), (54, 101),
        (54, 102), (54, 103), (54, 104), (54, 105), (54, 106), (55, 100), (55, 101), (55, 102),
        (55, 103), (55, 104), (55, 105), (55, 106), (56, 100), (56, 101), (56, 102), (56, 103),
        (56, 104), (56, 105), (56, 106), (56, 107), (57, 101), (57, 102), (57, 103), (57, 104),
        (57, 105), (57, 106), (57, 107), (57, 108), (58, 102), (58, 103), (58, 104), (58, 105),
        (58, 106), (58, 107), (58, 108), (59, 102), (59, 103), (59, 104), (59, 105), (59, 106),
        (59, 107), (60, 102), (60, 103), (60, 104), (60, 105), (60, 106), (61, 102), (61, 103),
        (61, 104), (61, 105),
    ),
    "VA": ((72, 97), (72, 98), (73, 97), (73, 98)),
}  # fmt: skip

ODBL = "Open Database License (ODbL) 1.0"
CC0_URL = "https://creativecommons.org/publicdomain/zero/1.0/"
ODBL_URL = "https://opendatacommons.org/licenses/odbl/1-0/"

Point = tuple[float, float]


def metadata_url(layer: str) -> str:
    return f"{SITE}tiles/{layer}/metadata.json"


def tile_url(layer: str, x: int, y: int) -> str:
    return f"{SITE}tiles/{layer}/{ZOOM}/{x}/{y}.pbf"


_TILE = re.compile(rf"/tiles/([a-z_]+)/{ZOOM}/(\d+)/(\d+)\.pbf$")


def tile_of(url: str) -> tuple[int, int] | None:
    """The column and row of a tile's address, or None for any other address."""
    found = _TILE.search(url)
    return (int(found[2]), int(found[3])) if found else None


def check_metadata(body: bytes, layer: str, field: str) -> None:
    """The tile set's own description must still say what the reader expects: the layer, the
    field it reads, the address pattern and tiles down to zoom 8. Anything else stops the run,
    because a tile set made another way may come from another publisher under other terms.

    It must also say that nothing was merged or thinned out at zoom 8. The tile maker merges
    crowded features at the far zooms, and a merged line carries one line's voltage for all of
    them. On December 5, 2026 it did that at zooms 0 to 5 only."""
    try:
        meta = json.loads(body)
        inner = json.loads(meta["json"])
        layers = {v["id"]: v for v in inner["vector_layers"]}
    except (ValueError, KeyError, TypeError) as exc:
        raise LayoutChanged(f"the tile set's description cannot be read: {exc}") from exc
    if layer not in layers:
        raise LayoutChanged(f"the tile set no longer holds the layer {layer!r}")
    if field not in (layers[layer].get("fields") or {}):
        raise LayoutChanged(f"the layer {layer!r} no longer carries the field {field!r}")
    if meta.get("format") != "pbf":
        raise LayoutChanged(f"the tiles are no longer in the pbf format: {meta.get('format')!r}")
    try:
        deep_enough = int(meta["minzoom"]) <= ZOOM <= int(meta["maxzoom"])
    except (KeyError, TypeError, ValueError) as exc:
        raise LayoutChanged("the tile set's description gives no zoom levels") from exc
    if not deep_enough:
        raise LayoutChanged(f"the tile set no longer has zoom {ZOOM}")
    pattern = f"/datacenter-atlas/tiles/{layer}/{{z}}/{{x}}/{{y}}.pbf"
    if meta.get("tiles") != [pattern]:
        raise LayoutChanged(f"the tiles are served from another address: {meta.get('tiles')!r}")
    try:
        made = json.loads(meta["strategies"])[ZOOM]
    except (KeyError, TypeError, ValueError, IndexError) as exc:
        raise LayoutChanged(f"the description does not say how zoom {ZOOM} was made") from exc
    thinned = sorted(k for k in made if k.startswith(("coalesced", "dropped")))
    if thinned:
        raise LayoutChanged(f"features were merged or left out at zoom {ZOOM}: {thinned}")


# --- cutting a tile's features to the tile ----------------------------------------------------
#
# A tile carries a margin of what lies just past its edge, so neighbors can be drawn without a
# seam. Read whole, the margins would hold everything twice. Each feature is cut to the tile's
# own square.


def _cross(a: Point, b: Point, edge: int, value: float) -> Point:
    """Where the segment a-b meets the line x = value (edge 0) or y = value (edge 1)."""
    t = (value - a[edge]) / (b[edge] - a[edge])
    other = a[1 - edge] + t * (b[1 - edge] - a[1 - edge])
    return (value, other) if edge == 0 else (other, value)


def _inside(p: Point, edge: int, value: float, keep_less: bool) -> bool:
    return p[edge] <= value if keep_less else p[edge] >= value


_SIDES = ((0, 0.0, False), (0, float(EXTENT), True), (1, 0.0, False), (1, float(EXTENT), True))


def clip_ring(ring: list[Point]) -> list[Point] | None:
    """A closed ring cut to the tile's square, or None when nothing of it is inside."""
    points = ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else ring[:]
    for edge, value, keep_less in _SIDES:
        if not points:
            return None
        out: list[Point] = []
        for i, p in enumerate(points):
            q = points[i - 1]
            p_in, q_in = (_inside(p, edge, value, keep_less), _inside(q, edge, value, keep_less))
            if p_in != q_in:
                out.append(_cross(q, p, edge, value))
            if p_in:
                out.append(p)
        points = out
    cleaned = _tidy([(round(x), round(y)) for x, y in points])
    if cleaned and cleaned[0] == cleaned[-1]:
        cleaned.pop()
    if len(cleaned) < 3 or _area(cleaned) == 0:
        return None
    return [*cleaned, cleaned[0]]


def clip_line(path: list[Point]) -> list[list[Point]]:
    """A line cut to the tile's square. A line that leaves and comes back gives two pieces."""
    pieces = [path]
    for edge, value, keep_less in _SIDES:
        cut: list[list[Point]] = []
        for piece in pieces:
            current: list[Point] = []
            for i, p in enumerate(piece):
                p_in = _inside(p, edge, value, keep_less)
                if i:
                    q = piece[i - 1]
                    if p_in != _inside(q, edge, value, keep_less):
                        current.append(_cross(q, p, edge, value))
                        if not p_in:
                            cut.append(current)
                            current = []
                if p_in:
                    current.append(p)
            cut.append(current)
        pieces = [c for c in cut if len(c) >= 2]
    out = []
    for piece in pieces:
        cleaned = _tidy([(round(x), round(y)) for x, y in piece])
        if len(cleaned) >= 2:
            out.append(cleaned)
    return out


def _tidy(points: list[Point]) -> list[Point]:
    """The points with repeats in a row removed."""
    out: list[Point] = []
    for p in points:
        if not out or out[-1] != p:
            out.append(p)
    return out


def _area(ring: list[Point]) -> float:
    """Twice the signed area. In a tile, whose rows count downward, an outer ring is positive
    and a hole is negative."""
    return sum(ring[i - 1][0] * ring[i][1] - ring[i][0] * ring[i - 1][1] for i in range(len(ring)))


def _layer(body: bytes, layer: str) -> list[mvt.Feature]:
    for found in mvt.decode(body):
        if found.name != layer:
            continue
        if found.extent != EXTENT:
            raise LayoutChanged(f"a tile's grid is {found.extent} steps wide, not {EXTENT}")
        return found.features
    return []


def _world(points: list[Point], x: int, y: int) -> list[tuple[int, int]]:
    return [(x * EXTENT + int(px), y * EXTENT + int(py)) for px, py in points]


def pack(points: list[tuple[int, int]]) -> list[int]:
    """A path as its first point and then each step to the next: x, y, dx, dy, dx, dy."""
    out = [points[0][0], points[0][1]]
    for (ax, ay), (bx, by) in zip(points, points[1:], strict=False):
        out += [bx - ax, by - ay]
    return out


# --- transmission lines -------------------------------------------------------------------------

LINES_LAYER = "transmission"
LINES_FIELD = "voltage"


def _volts(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return int(value) if value == value and value > 0 else None  # NaN is not a voltage


def read_lines(body: bytes, x: int, y: int) -> list[tuple[int | None, list[tuple[int, int]]]]:
    """Each line in one tile: its voltage in volts where the map gives one, and its path in
    world steps. A line drawn as a closed loop is kept as the line it is."""
    out = []
    for feature in _layer(body, LINES_LAYER):
        if feature.kind not in (mvt.LINE, mvt.POLYGON):
            continue
        volts = _volts(feature.fields.get(LINES_FIELD))
        for path in feature.paths:
            for piece in clip_line([(float(px), float(py)) for px, py in path]):
                out.append((volts, _world(piece, x, y)))
    return out


# --- water service areas ------------------------------------------------------------------------

AREAS_LAYER = "usgs_water_supply"
AREAS_FIELD = "WSA_NAME"
# Names the site does not show. The areas are public water systems and their names are the
# Survey's, but a small system can carry its owner's name. On December 6, 2026 the three
# states' tiles held 3,266 names. The 389 with no word that marks a town, a company or a
# system were all read. One reads as a person's name alone. Its area is still drawn. The
# name is kept here as its SHA-256, so this public file does not print it either.
HELD_NAMES = frozenset({"3c10863f064c7df2646a306ab6966e4f2d1900d87c62caf0d8cdbe1630358a1b"})


def held(name: str | None) -> bool:
    """Whether the site holds this name back."""
    return bool(name) and hashlib.sha256(name.encode()).hexdigest() in HELD_NAMES


def read_areas(body: bytes, x: int, y: int) -> list[tuple[str | None, list[list[tuple[int, int]]]]]:
    """Each service area in one tile: the supplier's name as the Survey gives it, and the
    area's rings in world steps, the outer ring first and any holes after it."""
    out = []
    for feature in _layer(body, AREAS_LAYER):
        if feature.kind != mvt.POLYGON:
            continue
        raw = feature.fields.get(AREAS_FIELD)
        name = " ".join(str(raw).split()) or None if raw is not None else None
        shapes: list[list[list[tuple[int, int]]]] = []
        for path in feature.paths:
            floats = [(float(px), float(py)) for px, py in path]
            outer = _area(floats[:-1]) > 0
            ring = clip_ring(floats)
            if outer:
                shapes.append([_world(ring, x, y)] if ring else [])
            elif ring and shapes and shapes[-1]:
                shapes[-1].append(_world(ring, x, y))
        out += [(name, rings) for rings in shapes if rings]
    return out


# --- the two sources ----------------------------------------------------------------------------


class AtlasTiles(Collector):
    """One of the atlas's tile sets, read at zoom 8 over the radar's states.

    The run starts from the tile set's own description and takes each tile's address from the
    pattern that description gives. A tile that answers 404 is an empty tile, which is how
    tile sets say that nothing lies there. It is a note in the run and not an error.

    Tiles are asked for whole on every run. A tile that has not changed is not stored again.
    """

    layer: ClassVar[str]
    field_name: ClassVar[str]
    license: ClassVar[str]
    dead_links_are_notes: ClassVar[bool] = True
    conditional_requests: ClassVar[bool] = False

    def urls(self) -> list[str]:
        return [metadata_url(self.layer)]

    def tile_urls(self) -> list[str]:
        wanted = sorted({tile for tiles in TILES.values() for tile in tiles})
        return [tile_url(self.layer, x, y) for x, y in wanted]

    def read(self, body: bytes, x: int, y: int) -> list:
        raise NotImplementedError

    def follow(self, result: FetchResult) -> list[str]:
        if result.url == metadata_url(self.layer):
            check_metadata(result.body, self.layer, self.field_name)
            return self.tile_urls()
        tile = tile_of(result.url)
        if tile is None:
            raise LayoutChanged(f"not a tile of this set: {result.url}")
        self.read(result.body, *tile)  # a tile that cannot be read stops the run
        return []

    def facts(self, result: FetchResult) -> dict | None:
        return {"license": self.license, "file_last_modified": result.last_modified}


class Im3TransmissionLines(AtlasTiles):
    source_id = "us_im3_transmission_lines"
    layer = LINES_LAYER
    field_name = LINES_FIELD
    license = ODBL
    credit = (
        "Transmission lines: IM3 Open Source Data Center Atlas, Pacific Northwest National "
        "Laboratory, from OpenStreetMap. © OpenStreetMap contributors, Open Database License."
    )

    def read(self, body: bytes, x: int, y: int) -> list:
        return read_lines(body, x, y)


class Im3WaterServiceAreas(AtlasTiles):
    source_id = "us_im3_water_service_areas"
    layer = AREAS_LAYER
    field_name = AREAS_FIELD
    license = "CC0 1.0 Universal, as the U.S. Geological Survey marks its data release."
    credit = (
        "Water service areas: U.S. Geological Survey, Public-supply water service areas within "
        "the conterminous United States, 2017 (Buchwald and others, 2022), "
        "https://doi.org/10.5066/P9I22Z24, by way of the IM3 Open Source Data Center Atlas, "
        "Pacific Northwest National Laboratory."
    )

    def read(self, body: bytes, x: int, y: int) -> list:
        return read_areas(body, x, y)
