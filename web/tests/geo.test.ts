// A ZIP and a distance give the counties a subscriber is told about. Written first, against the
// Census Bureau files the site serves: web/public/geo/counties.json and zips.json.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import {
  countiesOf,
  countiesWithin,
  milesBetween,
  MILE_CHOICES,
  type CountyFeature,
} from "../src/lib/geo.ts";

const everyCounty: CountyFeature[] = JSON.parse(
  readFileSync(new URL("../public/geo/counties.json", import.meta.url), "utf8"),
).features;
// The counties the site lists today. The outline file also holds a pilot state's.
const counties = countiesOf(everyCounty, ["TX", "MI"]);
const zips: Record<string, [number, number]> = JSON.parse(
  readFileSync(new URL("../public/geo/zips.json", import.meta.url), "utf8"),
);

const near = (zip: string, miles: number) =>
  countiesWithin(zips[zip], miles, counties).map((c) => c.fips);

test("the files hold every Texas and Michigan county and the ZIPs near them", () => {
  assert.equal(counties.filter((c) => c.properties.state === "TX").length, 254);
  assert.equal(counties.filter((c) => c.properties.state === "MI").length, 83);
  assert.equal(counties.length, 337);
  for (const zip of ["76048", "48104", "49009", "43604", "75201"])
    assert.ok(zips[zip], zip);
  assert.equal(zips["10001"], undefined); // New York is out of reach
});

test("a distance between two points is in miles", () => {
  // Dallas to Austin, about 182 miles as the crow flies.
  const miles = milesBetween([32.7767, -96.797], [30.2672, -97.7431]);
  assert.ok(miles > 175 && miles < 190, String(miles));
});

test("no miles beyond the ZIP gives the county the ZIP sits in", () => {
  assert.deepEqual(near("76048", 0), ["48221"]); // Granbury, Hood County
  assert.deepEqual(near("48104", 0), ["26161"]); // Ann Arbor, Washtenaw County
});

test("more miles reach the neighboring counties, nearest first", () => {
  const within = near("76048", 25);
  assert.equal(within[0], "48221");
  for (const fips of ["48425", "48251", "48367"])
    assert.ok(within.includes(fips), fips); // Somervell, Johnson, Parker
  assert.ok(
    !within.includes("48113"),
    "Dallas County is farther than 25 miles",
  );
  assert.ok(near("76048", 100).includes("48113"));
});

test("a ZIP just outside both states reaches in only when miles allow", () => {
  assert.deepEqual(near("43604", 0), []); // Toledo, Ohio
  assert.ok(near("43604", 25).includes("26115")); // Monroe County, Michigan
});

test("the miles offered are the ones the database accepts", () => {
  assert.deepEqual(
    MILE_CHOICES.map((c) => c.miles),
    [0, 10, 25, 50, 100],
  );
});

test("the outline file holds the two Virginia pilot counties and no other", () => {
  const va = everyCounty.filter((c) => c.properties.state === "VA");
  assert.deepEqual(va.map((c) => c.properties.fips).sort(), ["51107", "51153"]);
  assert.deepEqual(va.map((c) => c.properties.name).sort(), [
    "Loudoun",
    "Prince William",
  ]);
});

test("a Virginia ZIP reaches a county only when the site lists Virginia", () => {
  const leesburg = zips["20175"];
  assert.ok(leesburg);
  assert.deepEqual(countiesWithin(leesburg, 0, counties), []);
  const listed = countiesOf(everyCounty, ["TX", "MI", "VA"]);
  assert.deepEqual(
    countiesWithin(leesburg, 0, listed).map((c) => c.fips),
    ["51107"],
  );
});
