// The owner's instruction of November 30, 2026: do not use the word "confirmed". An alert that
// a reviewer has checked is "reviewed". A reviewer "accepts" or rejects a site.
//
// The word read as if the radar had settled that a data center is coming. It has only checked
// records. A subscriber "verifies" an address. Only names a program reads keep the old word.

import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { problem, STATUS_NAMES } from "../src/lib/format.ts";
import { DECISION_CHOICES, FOR_EVERY_RECORD, guideFor } from "../src/lib/guidance.ts";

function files(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return files(path);
    return /\.(astro|tsx)$/.test(entry.name) ? [path] : [];
  });
}

/** The words a page shows a person: text between tags, and text in quotes that has a space. */
function shown(source: string): string[] {
  const lines: string[] = [];
  for (const raw of source.split("\n")) {
    const line = raw.trim();
    if (line.startsWith("//") || line.startsWith("*") || line.startsWith("/*") || line.startsWith("import ")) continue;
    if (line.startsWith("<!--")) continue;
    lines.push(line);
  }
  return lines;
}

// Names a program reads are not words a person sees: a column, a function, a stored value.
const ALLOWED = [
  /confirm_subscription|confirmed_at|confirmed_by_count|confirmations_required|email_confirmed_at/,
  /=== "confirm"|"confirm" \||"confirmed"\]|status === "confirmed"/,
  /\bconfirms\b|\bconfirm\b(?=[,)(])|async function confirm|await confirm\(/,
];

test("no page or component shows the word for an alert or a decision", () => {
  const found: string[] = [];
  for (const file of files(new URL("../src", import.meta.url).pathname)) {
    shown(readFileSync(file, "utf8")).forEach((line) => {
      if (!/confirm/i.test(line)) return;
      const rest = ALLOWED.reduce((text, allowed) => text.replace(new RegExp(allowed, "gi"), ""), line);
      if (/confirm/i.test(rest)) found.push(`${file.split("/src/")[1]}: ${line.slice(0, 140)}`);
    });
  }
  assert.deepEqual(found, []);
});

test("the words the reviewer's guidance writes do not use it either", () => {
  const guides = ["well_report", "agenda_keyword", "air_permit", "abatement_notice", "something_new"].map((kind) =>
    guideFor(
      {
        signal_type: kind,
        extracted: {
          reasons: [{ rule: "listed_company", listed_as: [{ name: "X", role: "owner", data_center: "Y" }] }],
          rule_making: { words: ["ordinance"] },
          item: { number: "2" },
        },
      },
      undefined,
    ),
  );
  const lines = [
    ...FOR_EVERY_RECORD,
    ...DECISION_CHOICES.map(([, text]) => text),
    ...Object.values(STATUS_NAMES),
    ...guides.flatMap((g) => [g.matched, g.where, ...g.find, ...g.check, ...g.otherwise]),
  ];
  for (const line of lines) assert.doesNotMatch(line, /confirm/i, line);
});

test("a reviewer accepts or rejects, and an accepted site's alert is called reviewed", () => {
  assert.deepEqual(DECISION_CHOICES.map(([value, text]) => [value, text.split(".")[0]]), [
    ["confirm", "Accept"], // the stored value is unchanged: the database's rules read it
    ["reject", "Reject"],
    ["unsure", "Unsure"],
  ]);
  assert.equal(STATUS_NAMES.confirmed, "Accepted");
});

test("the database's refusal to publish is put in the page's own words", () => {
  // The database wrote this message before the word was ruled out. Its text is not changed
  // there: the page rewords it for the administrator who sees it.
  assert.equal(
    problem({ message: "site 3 has 0 of 1 confirmations needed" }),
    "Site 3 has been accepted by 0 of the 1 reviewers needed.",
  );
  assert.equal(problem({ message: "site 3 has a standing rejection" }), "site 3 has a standing rejection");
  assert.equal(problem(new Error("something else")), "something else");
});
