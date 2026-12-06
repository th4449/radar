// Data centers that stand today, from the IM3 atlas: what the map draws and what it says.

import assert from "node:assert/strict";
import { test } from "node:test";
import {
  builtAsOf,
  builtCount,
  builtLine,
  builtOutlines,
  builtPoints,
  builtTotals,
  type BuiltPlace,
  type BuiltSet,
} from "../src/lib/context.ts";

function place(
  state: string,
  kind: BuiltPlace["kind"],
  more: Partial<BuiltPlace> = {},
): BuiltPlace {
  return {
    state,
    county: "Loudoun County",
    name: null,
    operator: null,
    sqft: null,
    kind,
    lon: -77.45,
    lat: 39.02,
    ...more,
  };
}

const copy = {
  document_id: 1,
  url: "https://immm-sfa.github.io/datacenter-atlas/im3_datacenter_centroids.geojson",
  retrieved_at: "2026-12-05T12:00:00+00:00",
  sha256: "a".repeat(64),
};

const SET: BuiltSet = {
  credit: "© OpenStreetMap contributors",
  license: "Open Database License (ODbL) 1.0",
  license_url: "https://opendatacommons.org/licenses/odbl/1-0/",
  atlas: "https://immm-sfa.github.io/datacenter-atlas/",
  places: [
    place("VA", "building", { name: "Amazon IAD-10", sqft: 112726 }),
    place("VA", "building"),
    place("VA", "campus", { sqft: 1299932 }),
    place("VA", "point"),
    place("TX", "building", { county: "Dallas County" }),
  ],
  outlines: [
    {
      state: "VA",
      county: "Loudoun County",
      name: "Amazon IAD-10",
      operator: "Amazon Web Services",
      sqft: 112726,
      kind: "building",
      type: "Polygon",
      coordinates: [
        [
          [-77.45, 39.02],
          [-77.45, 39.021],
          [-77.449, 39.021],
          [-77.45, 39.02],
        ],
      ],
    },
    {
      state: "TX",
      county: "Dallas County",
      name: null,
      operator: null,
      sqft: null,
      kind: "campus",
      type: "MultiPolygon",
      coordinates: [],
    },
  ],
  sources: [
    { ...copy, file_last_modified: "Sat, 14 Nov 2026 00:00:35 GMT" },
    { ...copy, document_id: 2, file_last_modified: "Sat, 14 Nov 2026 00:00:33 GMT" },
  ],
};

test("a state's data centers become points and its outlines stay its own", () => {
  const points = builtPoints(SET, "VA");
  assert.equal(points.features.length, 4);
  assert.deepEqual(points.features[0].geometry.coordinates, [-77.45, 39.02]);
  assert.equal(points.features[0].properties.name, "Amazon IAD-10");
  assert.equal(builtPoints(SET, "MI").features.length, 0);
  const outlines = builtOutlines(SET, "VA");
  assert.equal(outlines.features.length, 1);
  assert.equal(outlines.features[0].geometry.type, "Polygon");
  // An outline says what its point says, so a reader who clicks either learns the same.
  assert.deepEqual(outlines.features[0].properties, {
    name: "Amazon IAD-10",
    operator: "Amazon Web Services",
    county: "Loudoun County",
    kind: "building",
    sqft: 112726,
  });
  assert.equal(builtOutlines(SET, "TX").features[0].properties.kind, "campus");
});

test("a line says what was mapped and how big, and a campus's figure is land", () => {
  assert.equal(
    builtLine({ kind: "building", sqft: 112726 }),
    "Building outline of about 113,000 square feet.",
  );
  assert.equal(
    builtLine({ kind: "campus", sqft: 1299932 }),
    "Campus outline of about 1,300,000 square feet of land.",
  );
  assert.equal(builtLine({ kind: "building", sqft: null }), "Mapped as a building.");
  assert.equal(
    builtLine({ kind: "point", sqft: null }),
    "Mapped as a single point, with no outline.",
  );
});

test("totals count buildings, campuses and single points, never one number", () => {
  assert.deepEqual(builtTotals(SET, "VA"), { buildings: 2, campuses: 1, points: 1 });
  assert.equal(
    builtCount(builtTotals(SET, "VA")),
    "2 buildings, 1 campus and 1 single point",
  );
  assert.equal(builtCount(builtTotals(SET, "TX")), "1 building");
  assert.equal(builtCount(builtTotals(SET, "MI")), "none mapped");
});

test("the layer is dated by the atlas's own file, not by the day it was read", () => {
  assert.equal(builtAsOf(SET), "November 14, 2026");
  assert.equal(builtAsOf({ ...SET, sources: [copy] }), "");
});
