// The radar loop: the past year month by month. Written with the loop.

import assert from "node:assert/strict";
import { test } from "node:test";
import { countsThrough, loopMonths, monthName } from "../src/lib/heat.ts";

test("the loop runs from twelve months back through this month", () => {
  const months = loopMonths(new Date("2026-12-01T05:00:00Z"));
  assert.equal(months.length, 13);
  assert.equal(months[0], "2025-12-01");
  assert.equal(months[12], "2026-12-01");
});

test("a frame holds each county's records from the start through its month", () => {
  const rows = [
    { county_fips: "48221", state: "TX", month: "2026-01-01", records: 2 },
    { county_fips: "48221", state: "TX", month: "2026-03-01", records: 3 },
    { county_fips: "26161", state: "MI", month: "2026-02-01", records: 1 },
  ];
  assert.deepEqual([...countsThrough(rows, "2026-01-01")], [["48221", 2]]);
  assert.deepEqual([...countsThrough(rows, "2026-03-01")].sort(), [
    ["26161", 1],
    ["48221", 5],
  ]);
});

test("a month is named in words", () => {
  assert.equal(monthName("2026-03-01"), "March 2026");
});
