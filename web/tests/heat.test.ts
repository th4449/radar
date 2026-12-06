// The heat map's shades and words. Written with the map.

import assert from "node:assert/strict";
import { test } from "node:test";
import {
  countyLine,
  HEAT_STEPS,
  MAP_NOTE,
  NO_RECORDS,
  shade,
  stepLabel,
} from "../src/lib/heat.ts";

test("a county is darker the more records it holds", () => {
  assert.equal(shade(0), NO_RECORDS);
  assert.equal(shade(1), HEAT_STEPS[0][1]);
  assert.equal(shade(3), HEAT_STEPS[1][1]);
  assert.equal(shade(40), HEAT_STEPS[HEAT_STEPS.length - 1][1]);
});

test("the key names each step's range", () => {
  assert.deepEqual(
    HEAT_STEPS.map((_, i) => stepLabel(i)),
    ["1", "2 to 3", "4 to 7", "8 to 15", "16 or more"],
  );
});

test("a chosen county says what was gathered, never that a data center is coming", () => {
  assert.equal(
    countyLine("Hood County", 14, 2, true),
    "Hood County. 14 records gathered here in the past year. 2 reviewed alerts.",
  );
  assert.equal(
    countyLine("Hood County", 1, 0, true),
    "Hood County. 1 record gathered here in the past year.",
  );
  assert.equal(
    countyLine("Pecos County", 0, 0, false),
    "Pecos County. The radar does not read records here yet.",
  );
  for (const words of [MAP_NOTE, countyLine("Hood County", 9, 1, true)]) {
    assert.doesNotMatch(words, /will be built|planned|not reviewed/i);
    // "is coming" only where it is denied.
    assert.doesNotMatch(
      words.replace(/does not mean a data center is coming/g, ""),
      /is coming/i,
    );
  }
  // On the owner's word of December 2, 2026: the site counts, and says so. Cut short on the
  // owner's word of December 6, 2026: less text on the page.
  assert.equal(
    MAP_NOTE,
    "The shade counts public records from the past year. It is a count, not a forecast.",
  );
});
