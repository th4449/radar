import assert from "node:assert/strict";
import { test } from "node:test";
import { about, builtNear, builtNearLine } from "../src/lib/builtcheck.ts";
import type { BuiltOutline, BuiltPlace, BuiltSet } from "../src/lib/context.ts";

// A square about 110 meters on a side, with its southwest corner at the given spot.
function square(lon: number, lat: number): number[][][] {
  const e = lon + 0.00128;
  const n = lat + 0.001;
  return [[[lon, lat], [e, lat], [e, n], [lon, n], [lon, lat]]];
}

function outline(over: Partial<BuiltOutline>): BuiltOutline {
  return {
    state: "VA",
    county: "Loudoun County",
    name: null,
    operator: null,
    sqft: null,
    kind: "building",
    type: "Polygon",
    coordinates: square(-77.45, 39.02),
    ...over,
  };
}

function place(over: Partial<BuiltPlace>): BuiltPlace {
  return {
    state: "VA",
    county: "Loudoun County",
    name: null,
    operator: null,
    sqft: null,
    kind: "building",
    lon: -77.44936,
    lat: 39.0205,
    ...over,
  };
}

function set(places: BuiltPlace[], outlines: BuiltOutline[]): BuiltSet {
  return {
    credit: "",
    license: "",
    license_url: "",
    atlas: "",
    places,
    outlines,
    sources: [],
  };
}

const IAD = outline({ name: "Amazon IAD-10", operator: "Amazon Web Services" });
const CAMPUS = outline({
  kind: "campus",
  name: "Example Campus",
  type: "MultiPolygon",
  coordinates: [
    [[[-77.46, 39.01], [-77.44, 39.01], [-77.44, 39.03], [-77.46, 39.03], [-77.46, 39.01]]],
  ],
});

test("a spot on a building is on it, and a building comes before its campus", () => {
  const found = builtNear(set([place({})], [CAMPUS, IAD]), "VA", -77.4494, 39.0205);
  assert.equal(found.on?.name, "Amazon IAD-10");
  assert.equal(found.nearest?.meters, 0);
  assert.equal(found.near, 1);
  assert.equal(
    builtNearLine(found),
    "The marker falls on a data center that already stands: Amazon IAD-10, Amazon Web Services. One stands within 2 km.",
  );
});

test("a spot on a campus's land and off its buildings is inside the campus", () => {
  const found = builtNear(set([], [CAMPUS, IAD]), "VA", -77.455, 39.015);
  assert.equal(found.on?.kind, "campus");
  assert.equal(
    builtNearLine(found),
    "The marker falls inside a campus the atlas maps as a data center: Example Campus.",
  );
});

test("a spot beside a building is measured to its wall, not its middle", () => {
  // About 430 meters west of the building's west wall.
  const found = builtNear(set([place({})], [IAD]), "VA", -77.455, 39.0205);
  assert.equal(found.on, null);
  assert.ok(found.nearest && Math.abs(found.nearest.meters - 432) < 5);
  assert.equal(
    builtNearLine(found),
    "The nearest data center already built is Amazon IAD-10, Amazon Web Services, about 450 meters away. One stands within 2 km.",
  );
});

test("a data center held only as a point is measured to the point", () => {
  const lone = place({ kind: "point", name: null, lon: -77.45, lat: 39.05 });
  const found = builtNear(set([lone], []), "VA", -77.45, 39.02);
  assert.ok(found.nearest && Math.abs(found.nearest.meters - 3340) < 10);
  assert.equal(found.near, 0);
  assert.equal(
    builtNearLine(found),
    "The nearest data center already built is one the map does not name, about 3.3 km away.",
  );
});

test("nothing within reach is said plainly, and another state's are not looked at", () => {
  const far = builtNear(set([place({})], [IAD]), "VA", -77.6, 39.2);
  assert.deepEqual(far, { on: null, nearest: null, near: 0 });
  assert.equal(
    builtNearLine(far),
    "No data center already built stands within 5 km of the marker.",
  );
  const texas = builtNear(set([place({})], [IAD]), "TX", -77.4494, 39.0205);
  assert.deepEqual(texas, { on: null, nearest: null, near: 0 });
});

test("a campus is not counted beside its buildings, and a hole is outside", () => {
  const ringed = outline({
    name: "Ring",
    coordinates: [
      [[-77.46, 39.01], [-77.44, 39.01], [-77.44, 39.03], [-77.46, 39.03], [-77.46, 39.01]],
      [[-77.455, 39.015], [-77.445, 39.015], [-77.445, 39.025], [-77.455, 39.025], [-77.455, 39.015]],
    ],
  });
  const inHole = builtNear(set([], [ringed]), "VA", -77.45, 39.02);
  assert.equal(inHole.on, null);
  const counted = builtNear(
    set([place({}), place({ kind: "campus" }), place({ kind: "point" })], []),
    "VA",
    -77.4494,
    39.0205,
  );
  assert.equal(counted.near, 2);
});

test("a name that already holds the operator is not said twice", () => {
  const equinix = outline({ name: "Equinix DC21", operator: "Equinix" });
  const found = builtNear(set([], [equinix]), "VA", -77.4494, 39.0205);
  assert.equal(
    builtNearLine(found),
    "The marker falls on a data center that already stands: Equinix DC21.",
  );
});

test("distances are rounded the way a person would say them", () => {
  assert.equal(about(12), "about 50 meters");
  assert.equal(about(432), "about 450 meters");
  assert.equal(about(949), "about 950 meters");
  assert.equal(about(1040), "about 1.0 km");
  assert.equal(about(4630), "about 4.6 km");
});
