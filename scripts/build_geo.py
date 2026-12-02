"""Build the two place files the public site reads, from Census Bureau files.

    uv run --no-project --with pyshp --with shapely python -I scripts/build_geo.py RAW_DIR

RAW_DIR holds the unpacked downloads:

- county/cb_2024_us_county_5m.*  from
  https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_5m.zip
- zcta/2024_Gaz_zcta_national.txt  from
  https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_zcta_national.zip

It writes, under web/public/geo/:

- counties.json  every Texas and Michigan county outline and the two Virginia pilot counties,
  simplified, as GeoJSON. The heat map shades these, and a subscriber's ZIP and miles are
  measured against them.
- zips.json  the center point of each ZIP code area within 150 miles of those counties, as
  {"zip": [lat, lon]}. A ZIP code area is the Census Bureau's ZCTA, which follows ZIP codes
  closely but not exactly. Puerto Rico and the rest of the country are left out.

Census Bureau data is public domain. See docs/sources/census_geo.md.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import shapefile  # pyshp
from shapely.geometry import mapping, shape

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "web" / "public" / "geo"
STATES = {"48": "TX", "26": "MI", "51": "VA"}
# A pilot state keeps only its pilot counties. The same codes as config/counties_va.yaml;
# tests/test_web_data.py holds the two lists together.
ONLY = {"VA": frozenset({"51107", "51153"})}
MAX_MILES = 150
# About 300 meters. The outlines are drawn at state scale and measured to the mile.
TOLERANCE = 0.003


def counties(raw: Path) -> list[dict]:
    reader = shapefile.Reader(str(raw / "county" / "cb_2024_us_county_5m"))
    fields = [f[0] for f in reader.fields[1:]]
    out = []
    for rec in reader.shapeRecords():
        row = dict(zip(fields, rec.record, strict=True))
        if row["STATEFP"] not in STATES:
            continue
        only = ONLY.get(STATES[row["STATEFP"]])
        if only is not None and row["GEOID"] not in only:
            continue
        geom = shape(rec.shape.__geo_interface__).simplify(TOLERANCE, preserve_topology=True)
        out.append(
            {
                "type": "Feature",
                "properties": {
                    "fips": row["GEOID"],
                    "name": row["NAME"],
                    "state": STATES[row["STATEFP"]],
                },
                "geometry": _rounded(mapping(geom)),
            }
        )
    return sorted(out, key=lambda f: f["properties"]["fips"])


def _rounded(geom: dict) -> dict:
    def walk(c):
        if isinstance(c[0], (int, float)):
            return [round(c[0], 4), round(c[1], 4)]
        return [walk(x) for x in c]

    return {"type": geom["type"], "coordinates": walk(geom["coordinates"])}


def zips(raw: Path, features: list[dict]) -> dict[str, list[float]]:
    # A box around each state's counties, wider by the farthest a subscriber may reach.
    lat_pad = MAX_MILES / 69.0
    lon_pad = MAX_MILES / 50.0  # a degree of longitude is about 50 miles at 43 degrees north
    boxes = []
    for state in STATES.values():
        xs, ys = [], []
        for f in features:
            if f["properties"]["state"] != state:
                continue
            minx, miny, maxx, maxy = shape(f["geometry"]).bounds
            xs += [minx, maxx]
            ys += [miny, maxy]
        boxes.append((min(xs) - lon_pad, min(ys) - lat_pad, max(xs) + lon_pad, max(ys) + lat_pad))
    out: dict[str, list[float]] = {}
    lines = (raw / "zcta" / "2024_Gaz_zcta_national.txt").read_text().splitlines()
    head = [h.strip() for h in lines[0].split("\t")]
    for line in lines[1:]:
        row = dict(zip(head, (v.strip() for v in line.split("\t")), strict=False))
        lat, lon = float(row["INTPTLAT"]), float(row["INTPTLONG"])
        if row["GEOID"].startswith(("006", "007", "009")):
            continue  # Puerto Rico
        if any(b[0] <= lon <= b[2] and b[1] <= lat <= b[3] for b in boxes):
            out[row["GEOID"]] = [round(lat, 4), round(lon, 4)]
    return dict(sorted(out.items()))


def main(argv: list[str]) -> int:
    raw = Path(argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    features = counties(raw)
    (OUT / "counties.json").write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":"))
    )
    points = zips(raw, features)
    (OUT / "zips.json").write_text(json.dumps(points, separators=(",", ":")))
    by_state = {
        s: sum(1 for f in features if f["properties"]["state"] == s) for s in STATES.values()
    }
    print(f"counties: {by_state}, zips: {len(points)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
