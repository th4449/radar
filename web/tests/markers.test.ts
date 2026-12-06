// Where a reviewed alert is drawn on the map, and what the map says about its markers.

import assert from "node:assert/strict";
import { test } from "node:test";
import type { PublicAlert } from "../src/lib/alerts.ts";
import {
  alertMarkers,
  markerNote,
  ownMarkerLine,
  pointOf,
} from "../src/lib/markers.ts";

function alert(
  id: number,
  state: string,
  at: [number, number] | null,
  headline = `Alert ${id}`,
): PublicAlert {
  return {
    alert_id: id,
    site_id: id + 100,
    headline,
    body: "",
    published_at: "2026-12-04T00:00:00Z",
    confirmed_by_count: 1,
    status: "confirmed",
    state,
    county_fips: state === "VA" ? "51107" : "48453",
    label: "",
    geometry: at ? { type: "Point", coordinates: at } : null,
    sources: [],
    study_payers: [],
  };
}

const ALERTS = [
  alert(1, "VA", [-77.45, 39.02], "Loudoun County lists a rezoning"),
  alert(2, "VA", null),
  alert(3, "TX", [-97.6, 30.4]),
  alert(4, "VA", [-77.5, 38.98]),
];

test("an alert is a marker only where its record gives a place", () => {
  const markers = alertMarkers(ALERTS, "VA");
  assert.deepEqual(
    markers.map((m) => m.properties.id),
    [1, 4],
  );
  assert.deepEqual(markers[0].geometry, {
    type: "Point",
    coordinates: [-77.45, 39.02],
  });
  assert.equal(markers[0].properties.headline, "Loudoun County lists a rezoning");
  assert.ok(markers.every((m) => m.properties.chosen === false));
});

test("a state's map draws only that state's alerts", () => {
  assert.deepEqual(
    alertMarkers(ALERTS, "TX").map((m) => m.properties.id),
    [3],
  );
  assert.deepEqual(alertMarkers(ALERTS, "MI"), []);
});

test("the alert a page is about is marked as the chosen one, and drawn last", () => {
  const markers = alertMarkers(ALERTS, "VA", 1);
  assert.deepEqual(
    markers.map((m) => [m.properties.id, m.properties.chosen]),
    [
      [4, false],
      [1, true],
    ],
  );
});

test("a place that cannot be a place is never drawn", () => {
  const odd = [
    alert(5, "VA", [11700000, 7100000]),
    { ...alert(6, "VA", null), geometry: { type: "Polygon", coordinates: [] } },
  ];
  assert.deepEqual(alertMarkers(odd, "VA"), []);
  assert.equal(pointOf(odd[0]), null);
});

test("the map says what a marker is and how many alerts have one", () => {
  assert.equal(
    markerNote(ALERTS, ["VA"]),
    "A white marker is a reviewed alert, drawn where its public record places it. 2 of 3 reviewed alerts have a place on record.",
  );
  assert.equal(
    markerNote(ALERTS, ["VA", "TX"]),
    "A white marker is a reviewed alert, drawn where its public record places it. 3 of 4 reviewed alerts have a place on record.",
  );
  assert.equal(
    markerNote([ALERTS[2]], ["TX"]),
    "A white marker is a reviewed alert, drawn where its public record places it.",
  );
});

test("a map with no marker says nothing about markers", () => {
  assert.equal(markerNote(ALERTS, ["MI"]), "");
  assert.equal(markerNote([ALERTS[1]], ["VA"]), "");
});

test("the note never says a data center is planned or coming", () => {
  const note = markerNote(ALERTS, ["VA"]).toLowerCase();
  for (const word of ["planned", "coming", "confirmed", "will be built"])
    assert.ok(!note.includes(word), word);
});

test("an alert's own page says where its marker is, or plainly that it has none", () => {
  assert.equal(
    ownMarkerLine(alert(1, "VA", [-77.45, 39.02])),
    "The larger white marker is where this alert's record places it.",
  );
  assert.equal(
    ownMarkerLine(alert(2, "VA", null)),
    "This alert's record gives no place, so the map draws no marker for it.",
  );
});
