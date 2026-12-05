"""Reading rows from a county's ArcGIS map service, as its own query pages serve them.

A layer's query address takes a filter, a list of fields and a format. The radar asks for JSON
and names only the fields it keeps. A service answers 200 even when a query fails, with an
"error" object in place of rows, and cuts a long answer short with "exceededTransferLimit".
Either one stops the reader with LayoutChanged: a short list read as a whole one would
undercount.

A layer of land-use cases draws each case as a boundary. Where a collector asks for it, the
boundary comes in longitude and latitude, thinned to about ten meters, and the reader keeps one
point from it: the center of its largest part. The point says where the record is on the
County's map. A boundary can take in more land than any building.
"""

from __future__ import annotations

import datetime as dt
import json
from urllib.parse import urlencode

from collectors.base import LayoutChanged

# A box is west, south, east, north in degrees.
Box = tuple[float, float, float, float]
WGS84 = "4326"
THINNED_TO_DEGREES = "0.0001"  # about ten meters


def query_url(layer: str, where: str, fields: tuple[str, ...], *, shapes: bool = False) -> str:
    asked = {
        "where": where,
        "outFields": ",".join(fields),
        "returnGeometry": "true" if shapes else "false",
        "orderByFields": "OBJECTID",
        "f": "json",
    }
    if shapes:
        asked |= {
            "outSR": WGS84,
            "maxAllowableOffset": THINNED_TO_DEGREES,
            "geometryPrecision": "5",
        }
    return f"{layer}/query?" + urlencode(asked)


def _ring_center(ring: list) -> tuple[float, float, float] | None:
    """A ring's area and the center of that area. None if the ring is not a ring of numbers."""
    try:
        points = [(float(x), float(y)) for x, y, *_ in ring]
    except (TypeError, ValueError):
        return None
    if len(points) < 3:
        return None
    area = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1], strict=True):
        cross = x1 * y2 - x2 * y1
        area += cross
        cx += (x1 + x2) * cross
        cy += (y1 + y2) * cross
    if abs(area) < 1e-12:  # a sliver with no area: the middle of its corners
        return 0.0, sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)
    return abs(area) / 2, cx / (3 * area), cy / (3 * area)


def center(geometry: object, box: Box) -> dict | None:
    """One point for a boundary: the center of its largest part, to five places.

    None when the row has no boundary, or when the center falls outside the box. A service that
    ignored the request for longitude and latitude gives numbers far outside any county, and no
    point is better than a wrong one.
    """
    rings = geometry.get("rings") if isinstance(geometry, dict) else None
    if not isinstance(rings, list):
        return None
    centers = [c for c in (_ring_center(r) for r in rings if isinstance(r, list)) if c]
    if not centers:
        return None
    _, lon, lat = max(centers, key=lambda c: c[0])
    west, south, east, north = box
    if not (west <= lon <= east and south <= lat <= north):
        return None
    return {"lon": round(lon, 5), "lat": round(lat, 5)}


def text_filter(fields: tuple[str, ...], terms: tuple[str, ...]) -> str:
    """Rows where any field holds any term, whatever the capitals."""
    return " OR ".join(f"UPPER({f}) LIKE '%{t.upper()}%'" for f in fields for t in terms)


def rows(body: bytes, fields: tuple[str, ...], *, shapes_in: Box | None = None) -> list[dict]:
    """Each row's fields. Raises LayoutChanged on an error, a cut answer or a missing field.

    With a box, each row also carries "point": the center of its boundary, or None.
    """
    try:
        answer = json.loads(body)
    except ValueError as exc:
        raise LayoutChanged(f"the map service's answer is not JSON: {exc}") from exc
    if not isinstance(answer, dict):
        raise LayoutChanged("the map service's answer is not an object")
    if "error" in answer:
        raise LayoutChanged(f"the map service refused the query: {str(answer['error'])[:200]}")
    if answer.get("exceededTransferLimit"):
        raise LayoutChanged("the map service cut the answer short: more rows than one page")
    features = answer.get("features")
    if not isinstance(features, list):
        raise LayoutChanged("the map service's answer has no rows")
    out = []
    for feature in features:
        row = feature.get("attributes") if isinstance(feature, dict) else None
        if not isinstance(row, dict):
            raise LayoutChanged("a row has no fields")
        missing = [f for f in fields if f not in row]
        if missing:
            raise LayoutChanged(f"a row lacks the field {missing}")
        kept = {f: row[f] for f in fields}
        if shapes_in is not None:
            kept["point"] = center(feature.get("geometry"), shapes_in)
        out.append(kept)
    return out


def day(value: object) -> str | None:
    """A date field, which the service gives in milliseconds, as YYYY-MM-DD. None if empty."""
    if value in (None, ""):
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise LayoutChanged(f"a date field is not a number: {value!r}")
    return dt.datetime.fromtimestamp(value / 1000, dt.UTC).date().isoformat()


def text(value: object) -> str | None:
    if value is None:
        return None
    cleaned = " ".join(str(value).split())
    return cleaned or None
