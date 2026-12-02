// States by county code, and how the site names several states. Written with the Virginia pilot.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import {
  andList,
  boxAround,
  inStates,
  orList,
  STATE_BOX,
  STATE_PREFIX,
  stateOfFips,
} from "../src/lib/states.ts";

test("a county code gives its state, and another state's code gives none", () => {
  assert.equal(stateOfFips("48221"), "TX");
  assert.equal(stateOfFips("26161"), "MI");
  assert.equal(stateOfFips("51107"), "VA");
  assert.equal(stateOfFips("39049"), undefined);
  assert.equal(inStates("51153", ["TX", "MI"]), false);
  assert.equal(inStates("51153", ["VA"]), true);
});

test("several states read as a list with no comma before the last", () => {
  assert.equal(orList(["Texas"]), "Texas");
  assert.equal(orList(["Texas", "Michigan"]), "Texas or Michigan");
  assert.equal(
    orList(["Texas", "Michigan", "Virginia"]),
    "Texas, Michigan or Virginia",
  );
  assert.equal(
    andList(["Texas", "Michigan", "Virginia"]),
    "Texas, Michigan and Virginia",
  );
});

test("every state with a prefix has a box, and one box holds them all", () => {
  for (const state of Object.keys(STATE_PREFIX))
    assert.ok(STATE_BOX[state], state);
  assert.deepEqual(boxAround(["TX", "MI"]), [-106.65, 25.84, -82.41, 48.31]);
  const [west, south, east, north] = boxAround(["VA"]);
  assert.ok(west < -77.5 && east > -77.5 && south < 38.8 && north > 39);
});

test("the outlines hold the two Virginia pilot counties and no other Virginia county", () => {
  const counties = JSON.parse(
    readFileSync(
      new URL("../public/geo/counties.json", import.meta.url),
      "utf8",
    ),
  ).features;
  const va = counties
    .filter(
      (c: { properties: { state: string } }) => c.properties.state === "VA",
    )
    .map(
      (c: { properties: { fips: string; name: string } }) =>
        `${c.properties.fips} ${c.properties.name}`,
    );
  assert.deepEqual(va, ["51107 Loudoun", "51153 Prince William"]);
});

test("the site lists a state only when the export does, whatever the outlines hold", () => {
  const places = JSON.parse(
    readFileSync(new URL("../src/lib/places.json", import.meta.url), "utf8"),
  );
  const listed = places.states.map((s: { code: string }) => s.code);
  for (const code of listed) assert.ok(STATE_PREFIX[code], code);
});
