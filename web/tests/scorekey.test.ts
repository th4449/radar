// The key beside a site's score: what points, confidence, decay and "counts for" mean.
// Written first. Every number in it comes from config/scoring.yaml by way of places.json.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { scoreKey, workedRow, type ScoringInfo } from "../src/lib/scorekey.ts";

const NAMES: Record<string, string> = {
  air_permit: "Air permit application",
  well_report: "Well report",
  agenda_keyword: "Agenda item",
};
const name = (kind: string) => NAMES[kind] ?? kind;

const SCORING: ScoringInfo = {
  placeholder: true,
  points: { air_permit: 30, well_report: 15, agenda_keyword: 5 },
  half_life_days: { air_permit: 365, well_report: 365, agenda_keyword: 365 },
  confidence: {
    direct_term: 0.9,
    listed_company: 0.5,
    listed_company_loose: 0.3,
    project_code_name: 0.3,
    code_word: 0.3,
  },
  bonus: { min_signal_types: 2, window_days: 365, points: 20 },
  review_threshold: 3,
};

function row(term: string) {
  const found = scoreKey(SCORING, name).find((r) => r.term === term);
  assert.ok(found, term);
  return found.meaning;
}

test("the key explains each column of the score table, in the table's order, then the total", () => {
  assert.deepEqual(
    scoreKey(SCORING, name).map((r) => r.term),
    ["Points", "Confidence", "Decay", "Counts for", "Bonus", "Score"],
  );
});

test("points are listed by what each kind of record is worth, highest first", () => {
  assert.match(row("Points"), /30 for an air permit application/);
  assert.match(row("Points"), /15 for a well report/);
  assert.match(row("Points"), /5 for an agenda item/);
  assert.ok(row("Points").indexOf("30 for") < row("Points").indexOf("15 for"));
});

test("confidence names each rule and its number", () => {
  const meaning = row("Confidence");
  assert.match(meaning, /from 0 to 1/);
  assert.match(meaning, /0\.9 when the record uses the words "data center"/);
  assert.match(meaning, /0\.5 when the company is on the Comptroller's/);
  assert.match(meaning, /0\.3 when the company's name is close/);
  assert.match(meaning, /0\.3 for a project code name/);
  assert.match(meaning, /0\.3 for a code word/);
  assert.match(meaning, /takes the highest/);
});

test("decay says what the age leaves and how fast it halves", () => {
  assert.match(row("Decay"), /dated today is 1/);
  assert.match(row("Decay"), /halves every 365 days/);
  const mixed = scoreKey(
    { ...SCORING, half_life_days: { ...SCORING.half_life_days, well_report: 180 } },
    name,
  ).find((r) => r.term === "Decay")!.meaning;
  assert.match(mixed, /180 days for a well report/);
});

test("counts for is the three multiplied, and the score is their sum with the bonus", () => {
  assert.match(row("Counts for"), /Points times confidence times decay/);
  assert.match(row("Bonus"), /20 points when 2 or more different kinds of record/);
  assert.match(row("Bonus"), /within 365 days/);
  assert.match(row("Score"), /counts once, by its strongest signal/);
  assert.match(row("Score"), /3 or more goes to the review queue/);
});

test("a row of the table is worked through with its own numbers", () => {
  assert.equal(
    workedRow({ signal_type: "well_report", points: 15, confidence: 0.9, decay: 0.9981, value: 13.47 }, name),
    "The well report row: 15 times 0.9 times 0.9981 comes to 13.47.",
  );
  assert.equal(workedRow(undefined, name), "");
});

test("the key builds from the numbers the site really ships", () => {
  const data = JSON.parse(readFileSync(new URL("../src/lib/places.json", import.meta.url), "utf8"));
  const key = scoreKey(data.scoring, name);
  assert.equal(key.length, 6);
  for (const { meaning } of key) {
    assert.ok(meaning.length > 30);
    assert.doesNotMatch(meaning, /undefined|NaN|\[object/);
    assert.doesNotMatch(meaning, /[—–]/);
  }
});
