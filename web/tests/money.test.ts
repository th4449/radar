// What the state money section says. Written with it.

import assert from "node:assert/strict";
import { test } from "node:test";
import { dayName, dollars, moneyLine, span } from "../src/lib/money.ts";

test("dollars are compact", () => {
  assert.equal(dollars(6178562.35), "$6.2M");
  assert.equal(dollars(520000), "$520K");
  assert.equal(dollars(5636.26), "$5.6K");
  assert.equal(dollars(950), "$950");
  // December 2, 2026: the unit was chosen before rounding, and there was no billions step.
  assert.equal(dollars(1234567890), "$1.2B");
  assert.equal(dollars(999999), "$1.0M");
  assert.equal(dollars(9999), "$10K");
});

test("a date is a calendar day in any time zone", () => {
  assert.equal(dayName("2025-06-20"), "June 20, 2025");
  assert.equal(
    span("2023-01-24", "2026-09-24"),
    "January 2023 to September 2026",
  );
});

test("the opening says what was given and never what it bought", () => {
  const line = moneyLine({
    state: {
      code: "TX",
      name: "Texas",
      amount: 6178562.35,
      contributions: 1313,
      first_date: "2023-01-24",
      last_date: "2026-09-24",
    },
  } as never);
  assert.equal(
    line,
    "Utilities, pipeline companies, data center operators, cloud companies and developers in the study gave $6.2M in 1,313 contributions reported in Texas filings, January 2023 to September 2026.",
  );
  assert.doesNotMatch(line, /bought|caused|in exchange|influence/i);
});
