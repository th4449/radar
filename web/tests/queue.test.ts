// The review queue: what each row says about decisions, and which rows come first.
// Written first.

import assert from "node:assert/strict";
import { test } from "node:test";
import {
  decisionName,
  needsMe,
  orderForMe,
  progressLine,
  QUEUE_TABS,
  readyToPublish,
} from "../src/lib/queue.ts";

const me = "u-me";
const other = "u-other";

test("a decision is shown in words, never as the stored value", () => {
  assert.equal(decisionName("confirm"), "Accepted");
  assert.equal(decisionName("reject"), "Rejected");
  assert.equal(decisionName("unsure"), "Unsure");
  assert.equal(decisionName(undefined), "None yet");
});

test("a row says how far it is toward a decision", () => {
  assert.equal(progressLine([], 2), "No decision yet. 2 acceptances needed.");
  assert.equal(
    progressLine(
      [{ reviewer_id: other, decision: "confirm", reversed_at: null }],
      2,
    ),
    "Accepted by 1 of the 2 needed.",
  );
  // Enough acceptances and no rejection: the site waits only for an administrator to publish.
  assert.equal(
    progressLine(
      [{ reviewer_id: other, decision: "confirm", reversed_at: null }],
      1,
    ),
    "Accepted by 1 of the 1 needed. Ready to publish.",
  );
  assert.equal(
    progressLine(
      [
        { reviewer_id: other, decision: "confirm", reversed_at: null },
        { reviewer_id: me, decision: "reject", reversed_at: null },
      ],
      1,
    ),
    "Accepted by 1 of the 1 needed. Rejected by 1.",
  );
  // A reversed decision no longer counts.
  assert.equal(
    progressLine(
      [{ reviewer_id: other, decision: "confirm", reversed_at: "2026-11-30" }],
      1,
    ),
    "No decision yet. 1 acceptance needed.",
  );
  assert.equal(
    progressLine(
      [{ reviewer_id: other, decision: "unsure", reversed_at: null }],
      1,
    ),
    "Accepted by 0 of the 1 needed. Unsure: 1.",
  );
});

test("a site in review waits for me until I decide", () => {
  const open = { status: "in_review", reviews: [] };
  assert.equal(needsMe(open, me), true);
  const decided = {
    status: "in_review",
    reviews: [{ reviewer_id: me, decision: "confirm", reversed_at: null }],
  };
  assert.equal(needsMe(decided, me), false);
  const reversed = {
    status: "in_review",
    reviews: [
      { reviewer_id: me, decision: "confirm", reversed_at: "2026-11-30" },
    ],
  };
  assert.equal(needsMe(reversed, me), true);
  assert.equal(needsMe({ status: "confirmed", reviews: [] }, me), false);
});

test("rows that wait for me come first, then the most records, then the newest", () => {
  const rows = [
    {
      id: 1,
      status: "in_review",
      first_signal_at: "2026-11-01",
      signals: [{}, {}, {}, {}],
      reviews: [{ reviewer_id: me, decision: "confirm", reversed_at: null }],
    },
    {
      id: 2,
      status: "in_review",
      first_signal_at: "2026-10-01",
      signals: [{}],
      reviews: [],
    },
    {
      id: 3,
      status: "in_review",
      first_signal_at: "2026-09-01",
      signals: [{}, {}],
      reviews: [],
    },
    {
      id: 4,
      status: "in_review",
      first_signal_at: "2026-11-15",
      signals: [{}],
      reviews: [],
    },
    { id: 5, status: "in_review", first_signal_at: null, signals: [{}], reviews: [] },
  ];
  assert.deepEqual(
    orderForMe(rows, me).map((r) => r.id),
    [3, 4, 2, 5, 1],
  );
});

test("the queue's words name no score", () => {
  for (const tab of QUEUE_TABS) {
    assert.doesNotMatch(tab.help, /scor|review line|threshold|points/i, tab.status);
  }
});

test("the queue's tabs are named in words and in the order a reviewer works", () => {
  assert.deepEqual(
    QUEUE_TABS.map((t) => [t.status, t.label]),
    [
      ["in_review", "Waiting for review"],
      ["candidate", "Candidates"],
      ["confirmed", "Published"],
      ["rejected", "Rejected"],
    ],
  );
  for (const tab of QUEUE_TABS)
    assert.doesNotMatch(tab.label + tab.help, /confirm/i);
});

test("a site is ready to publish with enough acceptances and no rejection", () => {
  const yes = { reviewer_id: other, decision: "confirm", reversed_at: null };
  const no = { reviewer_id: me, decision: "reject", reversed_at: null };
  assert.equal(readyToPublish([yes], 1), true);
  assert.equal(readyToPublish([yes], 2), false);
  assert.equal(readyToPublish([yes, no], 1), false);
  assert.equal(
    readyToPublish([{ ...yes, reversed_at: "2026-11-30" }], 1),
    false,
  );
});
