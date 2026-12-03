// A held state is read for reviewers only. The reviewer desk shows it. No public page does.
// Written first. See scripts/export_web_data.py and db/migrations/20261203000002_held_states.sql.

import assert from "node:assert/strict";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import {
  PILOT_READ_FIPS,
  PILOT_STATES,
  stateNameAny,
  whereLineAny,
} from "../src/lib/pilot.ts";
import { STATES } from "../src/lib/places.ts";

const root = new URL("../src/", import.meta.url).pathname;

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    return statSync(path).isDirectory() ? files(path) : [path];
  });
}

test("Virginia is held: the public list leaves it out and the reviewers' list has it", () => {
  assert.deepEqual(
    STATES.map((s) => s.code),
    ["TX", "MI"],
  );
  assert.deepEqual(
    PILOT_STATES.map((s) => s.code),
    ["VA"],
  );
  assert.deepEqual([...PILOT_READ_FIPS], ["51107"]); // Loudoun is read, Prince William is not
});

test("only the reviewer desk loads the held states", () => {
  const importers = files(root)
    .filter((f) => /\.(astro|tsx?|ts)$/.test(f))
    .filter((f) =>
      /from "(\.\.?\/)+(lib\/)?pilot(\.json|\.ts)?"/.test(
        readFileSync(f, "utf8"),
      ),
    )
    .map((f) => f.slice(root.length))
    .sort();
  assert.deepEqual(importers, [
    "components/Frame.tsx",
    "components/Home.tsx",
    "components/Pilot.tsx",
    "components/Queue.tsx",
    "components/SitePage.tsx",
    "lib/pilot.ts",
  ]);
  // Each of those is drawn only by a page under /review/.
  const pages = files(join(root, "pages")).filter((f) => f.endsWith(".astro"));
  for (const name of ["Frame", "Home", "Pilot", "Queue", "SitePage"]) {
    const users = pages
      .filter((f) =>
        new RegExp(`from "(\\.\\./)+components/${name}"`).test(
          readFileSync(f, "utf8"),
        ),
      )
      .map((f) => f.slice(root.length));
    for (const page of users) assert.match(page, /^pages\/review\//, page);
  }
  // No public page names the state.
  for (const page of pages.map((f) => f.slice(root.length))) {
    if (page.startsWith("pages/review/")) continue;
    assert.doesNotMatch(
      readFileSync(join(root, page), "utf8"),
      /Virginia/,
      page,
    );
  }
});

test("the reviewer desk names a held state's counties", () => {
  assert.equal(whereLineAny("VA", "51107"), "Loudoun County, Virginia");
  assert.equal(whereLineAny("VA", "51153"), "Prince William County, Virginia");
  assert.equal(whereLineAny("TX", "48221"), "Hood County, Texas");
  assert.equal(stateNameAny("VA"), "Virginia");
  assert.equal(stateNameAny("MI"), "Michigan");
});
