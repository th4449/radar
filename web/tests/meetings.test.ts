// What the upcoming meetings say. Written with the list.

import assert from "node:assert/strict";
import { test } from "node:test";
import { meetingLine, MEETINGS_NOTE, whoMeets } from "../src/lib/meetings.ts";

const base = {
  meeting_date: "2026-12-08",
  county_fips: "48221",
  state: "TX",
  reference: "City of Granbury, meeting of December 8, 2026",
  page: "https://example.gov/agendas",
  terms: ["data center"],
  rule_making: false,
};

test("a meeting names the government and the words its agenda uses", () => {
  assert.equal(whoMeets(base.reference), "City of Granbury");
  assert.equal(meetingLine(base), 'The agenda uses the words "data center".');
  assert.match(
    meetingLine({
      ...base,
      terms: ["data center", "hyperscale"],
      rule_making: true,
    }),
    /"data center" and "hyperscale"\. The words sit beside the language of a rule/,
  );
});

test("the meetings never say a data center is planned", () => {
  for (const words of [MEETINGS_NOTE, meetingLine(base)])
    assert.doesNotMatch(words, /planned|is coming|will be built/i);
  assert.match(MEETINGS_NOTE, /about something else/);
});
