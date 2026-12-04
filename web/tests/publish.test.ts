// The administrator's list of accepted sites that have no public alert yet.
// Written first.
//
// The page saves an administrator opening each site in turn. It does not publish by itself:
// each alert is read and published one at a time. The database still decides whether a site
// may be published at all.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import {
  alertOf,
  countLine,
  notListed,
  startingText,
  waitingToPublish,
  type PublishRow,
} from "../src/lib/publish.ts";

const accept = { reviewer_id: "u-1", decision: "confirm", reversed_at: null };
const reject = { reviewer_id: "u-2", decision: "reject", reversed_at: null };
const unsure = { reviewer_id: "u-2", decision: "unsure", reversed_at: null };

const record = {
  id: 1,
  signal_type: "zoning_application",
  event_date: "2026-11-02",
  summary: "Application ZMAP-2026-0001",
  extracted: { reference: "Loudoun County application ZMAP-2026-0001" },
};

function row(over: Partial<PublishRow>): PublishRow {
  return {
    id: 1,
    state: "VA",
    county_fips: "51107",
    label: "Site 1",
    status: "in_review",
    first_signal_at: "2026-11-02T00:00:00Z",
    signals: [record],
    reviews: [accept],
    alerts: null,
    ...over,
  };
}

test("an accepted site with no alert is listed", () => {
  assert.deepEqual(
    waitingToPublish([row({})], 1, []).map((r) => r.id),
    [1],
  );
});

test("a site without the acceptances it needs is not listed", () => {
  assert.deepEqual(waitingToPublish([row({ reviews: [] })], 1, []), []);
  assert.deepEqual(waitingToPublish([row({ reviews: [unsure] })], 1, []), []);
  assert.deepEqual(waitingToPublish([row({})], 2, []), []);
  // A reversed acceptance does not stand.
  assert.deepEqual(
    waitingToPublish(
      [row({ reviews: [{ ...accept, reversed_at: "2026-12-01T00:00:00Z" }] })],
      1,
      [],
    ),
    [],
  );
});

test("a standing rejection keeps a site off the list, whatever else it holds", () => {
  assert.deepEqual(waitingToPublish([row({ reviews: [accept, reject] })], 1, []), []);
});

test("a site whose alert is public is not listed again", () => {
  const published = { id: 9, headline: "H", body: "B", published_at: "2026-12-01T00:00:00Z" };
  assert.deepEqual(waitingToPublish([row({ alerts: published })], 1, []), []);
  // The database answers with one row or a list of one. Both are read.
  assert.deepEqual(waitingToPublish([row({ alerts: [published] })], 1, []), []);
});

test("a site with a saved draft is listed, and the draft is what the boxes start with", () => {
  const draft = { id: 9, headline: "Saved headline", body: "Saved body", published_at: null };
  const [one] = waitingToPublish([row({ alerts: [draft] })], 1, []);
  assert.equal(alertOf(one)?.id, 9);
  assert.deepEqual(startingText(one), {
    headline: "Saved headline",
    body: "Saved body",
    from: "saved",
  });
});

test("with no draft the boxes start with text made from the records, and say so", () => {
  const start = startingText(row({}));
  assert.equal(start.from, "records");
  assert.match(start.headline, /ZMAP-2026-0001/);
  assert.match(start.body, /ZMAP-2026-0001/);
  assert.match(start.body, /November 2, 2026/);
});

test("the records are read oldest first, as the site's page reads them", () => {
  const later = { ...record, id: 2, event_date: "2026-11-20", extracted: { reference: "Later record" } };
  const start = startingText(row({ signals: [later, record] }));
  assert.match(start.headline, /ZMAP-2026-0001/);
  assert.ok(start.body.indexOf("ZMAP-2026-0001") < start.body.indexOf("Later record"));
});

test("a site in a state read for reviewers only is not listed: nothing there can be published", () => {
  assert.deepEqual(waitingToPublish([row({})], 1, ["VA"]), []);
});

test("only a site waiting for review is listed", () => {
  for (const status of ["candidate", "confirmed", "rejected"]) {
    assert.deepEqual(waitingToPublish([row({ status })], 1, []), []);
  }
});

test("the list is in a fixed order: by state, then the newest first record", () => {
  const rows = [
    row({ id: 1, state: "VA", first_signal_at: "2026-10-01T00:00:00Z" }),
    row({ id: 2, state: "MI", first_signal_at: "2026-09-01T00:00:00Z" }),
    row({ id: 3, state: "VA", first_signal_at: "2026-11-01T00:00:00Z" }),
    row({ id: 4, state: "VA", first_signal_at: null }),
  ];
  assert.deepEqual(
    waitingToPublish(rows, 1, []).map((r) => r.id),
    [2, 3, 1, 4],
  );
});

test("the page says how many sites wait and how many it leaves out", () => {
  assert.equal(countLine(0), "No accepted site waits for an alert.");
  assert.equal(countLine(1), "1 accepted site waits for an alert.");
  assert.equal(countLine(47), "47 accepted sites wait for an alert.");
  const rows = [row({ id: 1 }), row({ id: 2, reviews: [unsure] }), row({ id: 3, reviews: [] })];
  assert.equal(notListed(rows, 1, []), 2);
  assert.equal(notListed([row({})], 1, []), 0);
  // A published or rejected site is not waiting for review, so it is not counted as left out.
  assert.equal(notListed([row({ status: "confirmed" })], 1, []), 0);
});

test("the page publishes one alert at a time and only an administrator sees it", () => {
  const page = readFileSync(
    new URL("../src/components/Publish.tsx", import.meta.url),
    "utf8",
  );
  assert.match(page, /<Frame need="admin">/);
  // No control publishes every site at once.
  assert.doesNotMatch(page, /publish (all|every)|Promise\.all/i);
  // The warning that the text is public is on the page.
  assert.match(page, /PUBLIC_TEXT_WARNING/);
});
