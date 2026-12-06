"""Data centers already on the ground, from the IM3 Open Source Data Center Atlas.

The atlas is a research data set of Pacific Northwest National Laboratory's IM3 project. Its
list of existing data centers is drawn from OpenStreetMap, a map that volunteers keep, and the
atlas's own site serves it as two files: one point for every data center, and the outline of
every building and campus that has one. The radar reads those two files once a month and keeps
the Texas, Virginia and Michigan rows. See docs/sources/us_im3_data_center_atlas.md.

This is context for the map. It is not a public record and it makes no signal: a data center
that stands today says nothing about a new one. The list is as complete as the volunteers'
map, and the atlas says so.

The atlas also publishes where a model places data centers in 2035. The radar does not read
those files. It counts records and predicts nothing.

License: Open Database License 1.0, from OpenStreetMap through the atlas. The rows the radar
keeps stay under that license, and every place they are shown credits OpenStreetMap's
contributors and the atlas.
"""

from __future__ import annotations

import json

from collectors.base import Collector, FetchResult, LayoutChanged, Reduced
from pipeline.entities import classify_party

SITE = "https://immm-sfa.github.io/datacenter-atlas/"
CENTROIDS = f"{SITE}im3_datacenter_centroids.geojson"
FOOTPRINTS = f"{SITE}im3_datacenter_footprints.geojson"
STATES = ("TX", "VA", "MI")
FIELDS = ("state_abb", "county", "operator", "name", "sqft", "type")
KINDS = ("point", "building", "campus")
LICENSE = "Open Database License (ODbL) 1.0"
LICENSE_URL = "https://opendatacommons.org/licenses/odbl/1-0/"
CREDIT = (
    "Existing data centers: IM3 Open Source Data Center Atlas, Pacific Northwest National "
    "Laboratory, from OpenStreetMap. © OpenStreetMap contributors, Open Database License."
)


# Every operator the atlas named in Texas, Virginia and Michigan on December 5, 2026, read one
# by one. Each is a company. An operator that is not on this list is not shown until a person
# has read it and added it here.
REVIEWED_OPERATORS = frozenset(
    {
        "Aligned",
        "Aligned Data Centers",
        "Aligned Data Centers, LLC",
        "Alpheus",
        "Amazon Web Services",
        "Bank of America",
        "BlackChamber Group",
        "CHRISTUS Health",
        "Centersquare",
        "CloudHQ",
        "Cologix",
        "Comcast",
        "Compass Datacenters",
        "CoreSite",
        "CoreSpace",
        "CyrusOne",
        "Cyxtera",
        "DC Blox",
        "DXC Technology",
        "DataBank",
        "Digital Fortress",
        "Digital Realty",
        "EdgeConneX",
        "EdgeCore",
        "Equinix",
        "Evocative",
        "Flexential",
        "Frost Bank",
        "GI Partners",
        "GVTC",
        "Google",
        "H5 Data Centers",
        "HEB",
        "Iron Mountain",
        "Lowe's",
        "Lumen Technologies",
        "Marathon Digital Holdings",
        "Meta",
        "Microsoft",
        "NTT",
        "PowerHouse",
        "PowerHouse Data Centers",
        "Prime",
        "QTS",
        "Quality Technology Services",
        "Quicken Loans",
        "Rackspace",
        "STACK Infrastructure",
        "Sabey Data Centers",
        "ScaleMatrix",
        "Sentinel Data Centers",
        "Skybox",
        "Stack Infrastructure",
        "Stream",
        "Stream Data Centers",
        "Switch",
        "TierPoint",
        "True North Data Solutions",
        "US Signal",
        "Valero",
        "Vantage Data Centers",
        "Verizon Wireless",
        "Visa",
        "Yondr",
    }
)
# How a reviewed operator's name begins, and three short forms the atlas's facility names use.
_OPERATOR_WORDS = frozenset(o.split()[0].lower() for o in REVIEWED_OPERATORS) | {
    "amazon",
    "aws",
    "qts",
}


def _features(body: bytes) -> list[dict]:
    try:
        answer = json.loads(body)
    except ValueError as exc:
        raise LayoutChanged(f"the atlas file is not JSON: {exc}") from exc
    features = answer.get("features") if isinstance(answer, dict) else None
    if not isinstance(features, list) or not features:
        raise LayoutChanged("the atlas file holds no features")
    return features


def _clean(value: object) -> str | None:
    cleaned = " ".join(str(value).split()) if value is not None else ""
    return cleaned or None


def _operator(value: object) -> str | None:
    """The operator, if it is one a person has read and found to be an organization.

    OpenStreetMap's operator field can hold a person's name. The atlas says it removes such
    rows. This is a second check, and the radar's own rule: a name that is not plainly an
    organization is not shown. The place stays on the map without it.
    """
    cleaned = _clean(value)
    return cleaned if cleaned in REVIEWED_OPERATORS else None


def _name(value: object) -> str | None:
    """A facility's name, if it reads as a facility and not as a person.

    Kept when it shows a company or public body, when it carries a number, as "Amazon IAD-10"
    and a street address do, or when it begins with a reviewed operator's name.
    """
    cleaned = _clean(value)
    if cleaned is None:
        return None
    if classify_party(cleaned).kind in ("company", "public_body"):
        return cleaned
    if any(ch.isdigit() for ch in cleaned):
        return cleaned
    if cleaned.split()[0].strip(",:").lower() in _OPERATOR_WORDS:
        return cleaned
    return None


def _row(feature: object) -> tuple[dict, dict] | None:
    """A feature's fields and geometry, if it is in one of the radar's states."""
    if not isinstance(feature, dict):
        raise LayoutChanged("a feature is not an object")
    props, geometry = feature.get("properties"), feature.get("geometry")
    if not isinstance(props, dict) or not isinstance(geometry, dict):
        raise LayoutChanged("a feature lacks its fields or its geometry")
    missing = [f for f in FIELDS if f not in props]
    if missing:
        raise LayoutChanged(f"a feature lacks the field {missing}")
    if props["state_abb"] not in STATES:
        return None
    if props["type"] not in KINDS:
        raise LayoutChanged(f"a feature has an unknown type: {props['type']!r}")
    sqft = props["sqft"]
    if sqft is not None and (isinstance(sqft, bool) or not isinstance(sqft, (int, float))):
        raise LayoutChanged(f"a floor area is not a number: {sqft!r}")
    kept = {
        "state": props["state_abb"],
        "county": _clean(props["county"]),
        "name": _name(props["name"]),
        "operator": _operator(props["operator"]),
        "sqft": round(sqft) if sqft else None,
        "kind": props["type"],
    }
    return kept, geometry


def _rounded(value: object) -> object:
    if isinstance(value, list):
        return [_rounded(v) for v in value]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise LayoutChanged(f"a coordinate is not a number: {value!r}")
    return round(value, 5)


def _whole(found: list[dict], what: str) -> None:
    for state in STATES:
        if not any(r["state"] == state for r in found):
            raise LayoutChanged(f"the atlas file gave no {what} in {state}")


def read_centroids(body: bytes) -> dict:
    """One row for each data center in the radar's states: where it is and what the atlas
    says about it."""
    out = []
    for feature in _features(body):
        if (row := _row(feature)) is None:
            continue
        kept, geometry = row
        spot = geometry.get("coordinates")
        if geometry.get("type") != "Point" or not isinstance(spot, list) or len(spot) < 2:
            raise LayoutChanged("a data center's point is not a point")
        lon, lat = _rounded(spot[:2])
        out.append({**kept, "lon": lon, "lat": lat})
    _whole(out, "data centers")
    out.sort(key=lambda r: (r["state"], r["county"] or "", r["name"] or "", r["lon"], r["lat"]))
    return {"places": out}


def read_footprints(body: bytes) -> dict:
    """The outline of each building and campus in the radar's states. A data center the atlas
    holds only as a point has no outline and is left to the other file."""
    out = []
    for feature in _features(body):
        if (row := _row(feature)) is None:
            continue
        kept, geometry = row
        if geometry.get("type") == "Point":
            continue
        if geometry.get("type") not in ("Polygon", "MultiPolygon"):
            raise LayoutChanged(f"an outline is not a polygon: {geometry.get('type')!r}")
        out.append(
            {
                **kept,
                "type": geometry["type"],
                "coordinates": _rounded(geometry.get("coordinates")),
            }
        )
    _whole(out, "outlines")
    out.sort(key=lambda r: (r["state"], r["kind"], json.dumps(r["coordinates"])))
    return {"outlines": out}


def read(body: bytes, url: str) -> dict:
    return read_centroids(body) if url == CENTROIDS else read_footprints(body)


class Im3DataCenterAtlas(Collector):
    source_id = "us_im3_data_center_atlas"

    def urls(self) -> list[str]:
        return [CENTROIDS, FOOTPRINTS]

    def reduce(self, result: FetchResult) -> Reduced | None:
        kept = read(result.body, result.url)
        rows = kept.get("places") or kept.get("outlines") or []
        return Reduced(
            body=json.dumps(kept, sort_keys=True, separators=(",", ":")).encode(),
            content_type="application/json",
            meta={
                "rows": len(rows),
                "file_last_modified": result.last_modified,
                "license": LICENSE,
            },
        )
