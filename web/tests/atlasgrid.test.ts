import assert from "node:assert/strict";
import { test } from "node:test";
import {
  type AreaSet,
  type LineSet,
  areaFeatures,
  areasAt,
  areasText,
  gridPoint,
  kilovolts,
  lineFeatures,
  lonLat,
  nearLineText,
  nearestLine,
  tilesAsOf,
  unpack,
} from "../src/lib/atlasgrid.ts";

const GRID = 1_048_576; // zoom 8, 4,096 steps a tile

// A spot in Loudoun County, and the grid point it falls on.
const SPOT: [number, number] = [-77.45, 39.02];
const [GX, GY] = gridPoint(GRID, ...SPOT).map(Math.round);

/** A path through grid points, packed the way the pipeline packs it. */
function pack(points: [number, number][]): number[] {
  const out = [points[0][0], points[0][1]];
  for (let i = 1; i < points.length; i++)
    out.push(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]);
  return out;
}

function lines(rows: [number, [number, number][]][]): LineSet {
  return {
    credit: "© OpenStreetMap contributors",
    license: "Open Database License (ODbL) 1.0",
    license_url: "https://opendatacommons.org/licenses/odbl/1-0/",
    atlas: "https://immm-sfa.github.io/datacenter-atlas/",
    zoom: 8,
    grid: GRID,
    sources: [],
    states: { VA: { lines: rows.map(([v, p]) => [v, pack(p)]) } },
  };
}

function areas(names: string[], rows: [number, [number, number][][]][]): AreaSet {
  return {
    credit: "U.S. Geological Survey",
    atlas: "https://immm-sfa.github.io/datacenter-atlas/",
    zoom: 8,
    grid: GRID,
    mapped_year: 2017,
    sources: [],
    states: {
      VA: { names, areas: rows.map(([n, rings]) => [n, rings.map(pack)]) },
    },
  };
}

/** A closed square of the given half width around a grid point. */
function box(x: number, y: number, half: number): [number, number][] {
  return [
    [x - half, y - half],
    [x + half, y - half],
    [x + half, y + half],
    [x - half, y + half],
    [x - half, y - half],
  ];
}

test("a grid point and its place turn into each other", () => {
  const [lon, lat] = lonLat(GRID, GX, GY);
  assert.ok(Math.abs(lon - SPOT[0]) < 0.0004 && Math.abs(lat - SPOT[1]) < 0.0004);
  assert.deepEqual(lonLat(GRID, GRID / 2, GRID / 2), [0, 0]);
});

test("a packed path is its first point and then each step", () => {
  assert.deepEqual(unpack([10, 20, 3, -2, 0, 5]), [
    [10, 20],
    [13, 18],
    [13, 23],
  ]);
});

test("a voltage reads in kilovolts and a missing one reads as nothing", () => {
  assert.equal(kilovolts(230000), "230 kV");
  assert.equal(kilovolts(34500), "34.5 kV");
  assert.equal(kilovolts(0), "");
});

test("lines become map features for their own state only", () => {
  const set = lines([[230000, [[GX, GY], [GX + 10, GY]]]]);
  const made = lineFeatures(set, "VA");
  assert.equal(made.features.length, 1);
  assert.equal(made.features[0].properties.kv, "230 kV");
  assert.equal(made.features[0].geometry.coordinates.length, 2);
  assert.equal(lineFeatures(set, "TX").features.length, 0);
});

test("the nearest line is measured to the line and not to its ends", () => {
  // A line running east to west ten steps north of the spot, its ends far off on both sides.
  const set = lines([
    [230000, [[GX - 500, GY - 10], [GX + 500, GY - 10]]],
    [500000, [[GX - 500, GY - 60], [GX + 500, GY - 60]]],
  ]);
  const found = nearestLine(set, "VA", ...lonLat(GRID, GX, GY));
  assert.ok(found);
  assert.equal(found.volts, 230000);
  // A step at this latitude is about 29.7 meters.
  assert.ok(found.meters > 270 && found.meters < 320, String(found.meters));
  assert.equal(
    nearLineText(found),
    "The nearest transmission line on the map is a 230 kV line, about 300 meters away.",
  );
});

test("a line with no voltage on the map says so", () => {
  const set = lines([[0, [[GX - 5, GY - 40], [GX + 5, GY - 40]]]]);
  const found = nearestLine(set, "VA", ...lonLat(GRID, GX, GY));
  assert.equal(
    nearLineText(found),
    "The nearest transmission line on the map is a line with no voltage given, about 1.2 km away.",
  );
});

test("no line within 5 km is said plainly, and another state's lines are not searched", () => {
  const far = lines([[230000, [[GX - 5, GY - 400], [GX + 5, GY - 400]]]]);
  assert.equal(nearestLine(far, "VA", ...lonLat(GRID, GX, GY)), null);
  assert.equal(
    nearLineText(null),
    "The map draws no transmission line within 5 km of the marker.",
  );
  const near = lines([[230000, [[GX - 5, GY - 4], [GX + 5, GY - 4]]]]);
  assert.equal(nearestLine(near, "TX", ...lonLat(GRID, GX, GY)), null);
});

test("a spot inside a service area gets the supplier's name", () => {
  const set = areas(["LOUDOUN WATER"], [[0, [box(GX, GY, 50)]]]);
  const spot = lonLat(GRID, GX, GY);
  assert.deepEqual(areasAt(set, "VA", ...spot), ["LOUDOUN WATER"]);
  assert.equal(
    areasText(areasAt(set, "VA", ...spot), 2017),
    "The U.S. Geological Survey's 2017 map puts the marker in the water service area it names LOUDOUN WATER.",
  );
  assert.equal(areaFeatures(set, "VA").features[0].properties.name, "LOUDOUN WATER");
});

test("a hole in a service area is outside it", () => {
  const set = areas(["LOUDOUN WATER"], [[0, [box(GX, GY, 50), box(GX, GY, 10)]]]);
  assert.deepEqual(areasAt(set, "VA", ...lonLat(GRID, GX, GY)), []);
  assert.deepEqual(areasAt(set, "VA", ...lonLat(GRID, GX + 30, GY)), [
    "LOUDOUN WATER",
  ]);
});

test("an area in pieces is named once, and two suppliers are both named", () => {
  const set = areas(
    ["LEESBURG, TOWN OF", "LOUDOUN WATER"],
    [
      [1, [box(GX, GY, 50)]],
      [1, [box(GX + 20, GY, 50)]],
      [0, [box(GX, GY + 20, 50)]],
    ],
  );
  const names = areasAt(set, "VA", ...lonLat(GRID, GX, GY));
  assert.deepEqual(names, ["LOUDOUN WATER", "LEESBURG, TOWN OF"]);
  assert.equal(
    areasText(names, 2017),
    "The U.S. Geological Survey's 2017 map puts the marker in the water service area it names LOUDOUN WATER and LEESBURG, TOWN OF.",
  );
});

test("a spot outside every area, and an area without a name, are said plainly", () => {
  const set = areas([], [[-1, [box(GX, GY, 50)]]]);
  assert.equal(
    areasText(areasAt(set, "VA", ...lonLat(GRID, GX, GY)), 2017),
    "The U.S. Geological Survey's 2017 map puts the marker in a public water service area whose name the radar does not show.",
  );
  assert.equal(
    areasText(areasAt(set, "VA", ...lonLat(GRID, GX + 500, GY)), 2017),
    "At the detail the radar keeps, the U.S. Geological Survey's 2017 map shows no public water service area at the marker.",
  );
});

test("the tiles' date is the newest the atlas's site gave", () => {
  assert.equal(
    tilesAsOf({
      sources: [
        { url: "a", retrieved_at: "x", file_last_modified: "Sat, 14 Nov 2026 00:00:35 GMT" },
        { url: "b", retrieved_at: "x", file_last_modified: "Mon, 02 Nov 2026 10:00:00 GMT" },
        { url: "c", retrieved_at: "x" },
      ],
    }),
    "November 14, 2026",
  );
  assert.equal(tilesAsOf({ sources: [] }), "");
});
