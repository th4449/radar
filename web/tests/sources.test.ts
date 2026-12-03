// What the Sources page says, and that scoring stays off every public page. Written with them.

import assert from "node:assert/strict";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { cadenceLine, notReadLine, placeOf } from "../src/lib/sources.ts";

const root = new URL("../src/", import.meta.url).pathname;
const places = JSON.parse(readFileSync(join(root, "lib/places.json"), "utf8"));

test("how a source is read says who reads it and whether it counts", () => {
  assert.equal(
    cadenceLine({ cadence: "weekly", by_hand: false, use: "signal" }),
    "Every week, by a program. Its records are signals and count toward a county.",
  );
  assert.match(
    cadenceLine({ cadence: "monthly", by_hand: true, use: "baseline" }),
    /^Every month, by a person, who saves the page in a browser\. No program asks the site for it\. It is a list of names/,
  );
  assert.match(
    cadenceLine({ cadence: "weekly", by_hand: false, use: "context" }),
    /adds nothing to a county's count\.$/,
  );
});

test("a released source says where its files came from", () => {
  assert.equal(
    cadenceLine({
      cadence: "once",
      by_hand: false,
      released: true,
      use: "context",
    }),
    "Once, by a person, from files the agency released under a records request. No program asks any site for them. Its records are kept for reviewers. They add nothing to a county's count.",
  );
});

test("a source that is not read says why", () => {
  assert.equal(notReadLine("restricted"), "Its terms bar a program.");
  assert.equal(notReadLine("blocked"), "Its site refuses the reader.");
  assert.equal(notReadLine("not_checked"), "Its terms are not checked yet.");
});

test("a countrywide source is placed in the United States", () => {
  const states = [{ code: "TX", name: "Texas" }];
  assert.equal(placeOf("TX", states), "Texas");
  assert.equal(placeOf("US", states), "United States");
});

test("every listed source has a kind the page shows, and words for each column", () => {
  const kinds = new Set(places.source_kinds.map((k: { id: string }) => k.id));
  for (const s of places.sources) {
    assert.ok(kinds.has(s.kind), s.id);
    for (const field of ["publisher", "record", "cannot"])
      assert.ok(s[field].length > 10, `${s.id} ${field}`);
    assert.doesNotMatch(
      `${s.record} ${s.cannot}`,
      /data center is (coming|planned)|will be built/i,
    );
  }
});

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    return statSync(path).isDirectory() ? files(path) : [path];
  });
}

test("scoring is for reviewers: no public page or shared file holds it", () => {
  // The file every public page loads has no scoring number.
  assert.equal(places.scoring, undefined);
  // Only the reviewers' check panel imports the scoring file.
  const importers = files(root)
    .filter((f) => /\.(astro|tsx?|ts)$/.test(f))
    .filter((f) =>
      /from "(\.\.?\/)+(lib\/)?scoring(\.json)?"/.test(readFileSync(f, "utf8")),
    )
    .map((f) => f.slice(root.length))
    .sort();
  assert.deepEqual(importers, ["components/Check.tsx", "lib/scoring.ts"]);
  // The public pages do not describe scoring.
  for (const page of [
    "pages/methodology/index.astro",
    "pages/index.astro",
    "pages/sources/index.astro",
  ]) {
    const text = readFileSync(join(root, page), "utf8");
    assert.doesNotMatch(
      text,
      /\bpoints\b|half[- ]life|\bscored?\b|\bscoring\b|threshold/i,
      page,
    );
  }
});

test("the map carries no turning beam", () => {
  const css = readFileSync(join(root, "styles/site.css"), "utf8");
  const map = readFileSync(join(root, "components/HeatMap.tsx"), "utf8");
  assert.doesNotMatch(css, /sweep|rotate: 360deg/);
  assert.doesNotMatch(map, /sweep/);
});
