import assert from "node:assert/strict";
import { test } from "node:test";
import {
  describe,
  fitCounties,
  fromRow,
  idFrom,
  pendingFor,
  toRow,
  tokenFrom,
} from "../src/lib/choices.ts";
import {
  countyName,
  countyPath,
  coverage,
  READ_FIPS,
  stateIsRead,
  whereLine,
} from "../src/lib/places.ts";

const HOOD = "48221";
const WASHTENAW = "26161";

test("a county is named, and one without a page is shown by its code", () => {
  assert.equal(countyName(HOOD), "Hood County");
  assert.equal(whereLine("TX", HOOD), "Hood County, Texas");
  assert.equal(countyPath(HOOD), "/tx/hood/");
  assert.equal(countyPath("48451"), "/tx/tom-green/");
  assert.equal(countyName("99999"), "County 99999");
  assert.equal(countyPath("99999"), null);
});

test("the site says a state is read only when a collector reads one of its sources", () => {
  assert.equal(stateIsRead("TX"), true);
  // Michigan's local agendas have been read since November 30, 2026.
  assert.equal(stateIsRead("MI"), true);
  assert.equal(stateIsRead("ZZ"), false);
});

test("counties of a state that was unticked are dropped", () => {
  const kept = fitCounties({
    states: ["TX"],
    counties: [HOOD, WASHTENAW],
    frequency: "weekly",
  });
  assert.deepEqual(kept.counties, [HOOD]);
});

test("no county list is written as null, never as an empty list", () => {
  assert.deepEqual(
    toRow({ states: ["MI", "TX"], counties: [], frequency: "weekly" }),
    {
      states: ["TX", "MI"],
      county_fips: null,
      frequency: "weekly",
      zip: null,
      radius_miles: null,
    },
  );
  assert.deepEqual(
    toRow({ states: ["TX"], counties: [HOOD], frequency: "each" }).county_fips,
    [HOOD],
  );
});

test("the choices are put in plain words", () => {
  assert.equal(
    describe({ states: ["TX", "MI"], counties: [HOOD], frequency: "weekly" }),
    "A weekly digest: Hood in Texas and all of Michigan.",
  );
  assert.equal(
    describe({ states: ["MI"], counties: [], frequency: "each" }),
    "An email for each alert: all of Michigan.",
  );
  assert.equal(describe({ states: [], counties: [], frequency: "weekly" }), "");
  assert.equal(
    describe({
      states: ["TX"],
      counties: [HOOD],
      frequency: "weekly",
      zip: "76048",
      miles: 25,
    }),
    "A weekly digest: alerts within 25 miles of ZIP 76048.",
  );
  assert.equal(
    describe({
      states: ["TX"],
      counties: [HOOD],
      frequency: "each",
      zip: "76048",
      miles: 0,
    }),
    "An email for each alert: alerts in the county ZIP 76048 is in.",
  );
});

test("a ZIP sign-up keeps its ZIP, its miles and the counties they reach", () => {
  const row = toRow({
    states: ["TX"],
    counties: ["48425", HOOD],
    frequency: "weekly",
    zip: "76048",
    miles: 25,
  });
  assert.deepEqual(row, {
    states: ["TX"],
    county_fips: [HOOD, "48425"],
    frequency: "weekly",
    zip: "76048",
    radius_miles: 25,
  });
  const back = fromRow(row);
  assert.equal(back.zip, "76048");
  assert.equal(back.miles, 25);
  // A ZIP that reaches into both states keeps the counties of both.
  const both = fitCounties({
    states: ["TX", "MI"],
    counties: [HOOD, WASHTENAW],
    frequency: "weekly",
    zip: "76048",
    miles: 100,
  });
  assert.deepEqual(both.counties, [HOOD, WASHTENAW]);
});

test("choices kept in the browser are used only for the same address within a day", () => {
  const now = 1_800_000_000_000;
  const raw = JSON.stringify({
    email: "Reader@Example.org",
    at: now - 60_000,
    choices: {
      states: ["TX", "OH"],
      counties: [HOOD, "bad"],
      frequency: "each",
    },
  });
  assert.deepEqual(pendingFor(raw, "reader@example.org", now), {
    states: ["TX"],
    counties: [HOOD],
    frequency: "each",
    zip: null,
    miles: null,
  });
  const zipRaw = JSON.stringify({
    email: "reader@example.org",
    at: now - 60_000,
    choices: {
      states: ["TX"],
      counties: [HOOD],
      frequency: "weekly",
      zip: "76048",
      miles: 25,
    },
  });
  const kept = pendingFor(zipRaw, "reader@example.org", now);
  assert.equal(kept?.zip, "76048");
  assert.equal(kept?.miles, 25);
  const forged = zipRaw.replace('"miles":25', '"miles":30');
  assert.equal(pendingFor(forged, "reader@example.org", now)?.zip, null);
  assert.equal(pendingFor(raw, "someone.else@example.org", now), null);
  assert.equal(
    pendingFor(raw, "reader@example.org", now + 25 * 60 * 60 * 1000),
    null,
  );
  assert.equal(pendingFor("{not json", "reader@example.org", now), null);
  assert.equal(pendingFor(null, "reader@example.org", now), null);
});

test("only a well formed token or id is read from a page address", () => {
  assert.equal(
    tokenFrom("?token=00000000-0000-4000-8000-000000000001"),
    "00000000-0000-4000-8000-000000000001",
  );
  assert.equal(tokenFrom("?token=anything"), null);
  assert.equal(tokenFrom(""), null);
  assert.equal(idFrom("?id=12", "id"), 12);
  assert.equal(idFrom("?id=12;drop", "id"), null);
  assert.equal(idFrom("?alert=7", "id"), null);
});

// --- how much of a state is read ----------------------------------------------------------------
// Michigan was turned on with local agendas in six counties of 83. The pages said "all 83".

test("a state read in every county it names is said to be read in all of them", () => {
  assert.equal(
    coverage({
      name: "Texas",
      counties: 30,
      read: ["A", "B"].concat(Array(28).fill("C")),
    }),
    "The radar reads records for 30 Texas counties today.",
  );
});

test("a state read in some of its counties names them and says the rest are not read", () => {
  assert.equal(
    coverage({
      name: "Michigan",
      counties: 83,
      read: ["Allegan", "Kalamazoo", "Monroe"],
    }),
    "The radar reads local meeting agendas in 3 of 83 Michigan counties today: Allegan, Kalamazoo and Monroe. It reads nothing in the other 80 yet.",
  );
  assert.equal(
    coverage({ name: "Michigan", counties: 83, read: ["Wayne"] }),
    "The radar reads local meeting agendas in 1 of 83 Michigan counties today: Wayne. It reads nothing in the other 82 yet.",
  );
});

test("a state read through another kind of record names that kind, not agendas", () => {
  assert.equal(
    coverage({
      name: "Virginia",
      counties: 2,
      read: ["Loudoun"],
      what: "county land-use applications",
    }),
    "The radar reads county land-use applications in 1 of 2 Virginia counties today: Loudoun. It reads nothing in the other one yet.",
  );
});

test("a state with nothing read says so", () => {
  assert.equal(
    coverage({ name: "Ohio", counties: 88, read: [] }),
    "No Ohio record source is read yet.",
  );
});

test("a county counts as read only where the radar reads records today", () => {
  // All 30 Texas counties it watches. In Michigan, the 6 whose agendas it reads.
  assert.equal([...READ_FIPS].filter((f) => f.startsWith("48")).length, 30);
  assert.equal([...READ_FIPS].filter((f) => f.startsWith("26")).length, 6);
  assert.ok(READ_FIPS.has(WASHTENAW));
  assert.ok(!READ_FIPS.has("26065"), "Ingham County is set up but not read");
});
