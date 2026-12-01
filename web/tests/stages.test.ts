// How far an alert's paper trail reaches. Written with the stages.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { STAGES, stageLine, stagesOf } from "../src/lib/stages.ts";

test("every signal type in the scoring rules sits at exactly one stage", () => {
  const yaml = readFileSync(
    new URL("../../config/scoring.yaml", import.meta.url),
    "utf8",
  );
  const block = yaml.split("signal_types:")[1].split(/\n\S/)[0];
  const types = [...block.matchAll(/^ {2}([a-z_]+):/gm)].map((m) => m[1]);
  assert.ok(types.length >= 8);
  for (const t of types)
    assert.equal(
      STAGES.filter((s) => s.types.includes(t)).length,
      1,
      `${t} must sit at one stage`,
    );
});

test("a stage counts the records of its kinds", () => {
  const marks = stagesOf(["agenda_keyword", "agenda_keyword", "air_permit"]);
  assert.deepEqual(
    marks.map((m) => m.records),
    [0, 2, 0, 1, 0],
  );
});

test("the line names the stages reached, in order", () => {
  assert.equal(
    stageLine(["air_permit", "agenda_keyword", "well_report"]),
    "Records at 3 of 5 stages: local approval, power and water and state permits.",
  );
  assert.equal(
    stageLine(["stormwater_notice"]),
    "Records at 1 of 5 stages: site work.",
  );
  assert.equal(stageLine([]), "No record yet at any of the five stages.");
});

test("the stages never say a data center is planned or built", () => {
  for (const s of STAGES)
    assert.doesNotMatch(`${s.name} ${s.means}`, /planned|will be|approved/i);
});
