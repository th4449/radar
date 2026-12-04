// State tax agreements on the reviewers' agreements page. See src/lib/agreements.ts.

import assert from "node:assert/strict";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import {
  byCounty,
  datedLine,
  fromRows,
  promised,
  spanLine,
  type Agreement,
} from "../src/lib/agreements.ts";

const COUNTIES = [
  { fips: "51107", name: "Loudoun" },
  { fips: "51153", name: "Prince William" },
];

function one(changes: Partial<Agreement> = {}): Agreement {
  return {
    id: 1,
    county_fips: "51107",
    kind: "Colocation",
    company: "Example Data LLC",
    dated: "2024-07-01",
    capital_investment: "$150,000,000",
    new_jobs: 50,
    performance_date: "June 30, 2029",
    note: "",
    storage_path: "ab/abcd.pdf",
    ...changes,
  };
}

test("a row from the database is read with its file's place in the archive", () => {
  const [row] = fromRows([
    {
      id: 7,
      county_fips: "51153",
      kind: "Landlord-tenant",
      company: "Example Owner LLC",
      dated: "2016-03-16",
      capital_investment: "$150 million",
      new_jobs: 50,
      performance_date: "June 30, 2020",
      note: "",
      document: { storage_path: "1c/1c42.pdf" },
    },
  ]);
  assert.equal(row.company, "Example Owner LLC");
  assert.equal(row.storage_path, "1c/1c42.pdf");
});

test("a file this reader may not open has no place to open", () => {
  const rows = fromRows([
    { id: 1, company: "A LLC", dated: "2020-01-01", document: null },
    {
      id: 2,
      company: "B LLC",
      dated: "2020-01-02",
      document: [{ storage_path: "aa/b.pdf" }],
    },
  ]);
  assert.deepEqual(
    rows.map((r) => r.storage_path),
    ["", "aa/b.pdf"],
  );
  assert.equal(rows[0].county_fips, null);
  assert.equal(rows[0].new_jobs, null);
});

test("what is not a row is left out", () => {
  assert.deepEqual(fromRows(null), []);
  assert.deepEqual(
    fromRows([null, "x", { id: "1", company: "A" }, { id: 3 }]),
    [],
  );
});

test("a date is written out, without a day when the file shows none", () => {
  assert.equal(datedLine("2018-05-15"), "May 15, 2018");
  assert.equal(datedLine("2013-08"), "August 2013");
  assert.equal(datedLine("2011-01"), "January 2011");
});

test("the floors are given in the agreement's own words", () => {
  assert.equal(promised(one()), "$150,000,000 and 50 new jobs");
  assert.equal(
    promised(one({ capital_investment: "$150 million", new_jobs: null })),
    "$150 million",
  );
  assert.equal(
    promised(one({ capital_investment: "", new_jobs: 1 })),
    "1 new job",
  );
});

test("a county's line counts its files and gives their years", () => {
  assert.equal(
    spanLine([
      one({ dated: "2011-05-05" }),
      one({ dated: "2026-07-08" }),
      one(),
    ]),
    "3 files, dated 2011 to 2026.",
  );
  assert.equal(spanLine([one({ dated: "2015-08-12" })]), "1 file, dated 2015.");
});

test("agreements are listed under the county each one names, oldest first", () => {
  const groups = byCounty(
    [
      one({ id: 1, dated: "2024-07-01" }),
      one({ id: 2, county_fips: "51153", dated: "2016-03-16" }),
      one({ id: 3, dated: "2011-05-05", company: "B LLC" }),
      one({ id: 4, dated: "2011-05-05", company: "A LLC" }),
      one({ id: 5, county_fips: null, dated: "2015-08-12" }),
    ],
    COUNTIES,
  );
  assert.deepEqual(
    groups.map((g) => [g.title, g.rows.map((r) => r.id)]),
    [
      ["Loudoun County", [4, 3, 1]],
      ["Prince William County", [2]],
      ["No county named", [5]],
    ],
  );
});

test("a county with no agreement is left out, and an unknown county is not dropped", () => {
  const groups = byCounty([one({ county_fips: "51059" })], COUNTIES);
  assert.deepEqual(
    groups.map((g) => [g.fips, g.rows.length]),
    [[null, 1]],
  );
});

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    return statSync(path).isDirectory() ? files(path) : [path];
  });
}

test("only the reviewers' agreements page reads the agreements or opens an archive file", () => {
  const root = new URL("../src/", import.meta.url).pathname;
  const sources = files(root).filter((f) => /\.(astro|tsx?)$/.test(f));
  const using = (pattern: RegExp) =>
    sources
      .filter((f) => pattern.test(readFileSync(f, "utf8")))
      .map((f) => f.slice(root.length));
  assert.deepEqual(using(/lib\/agreements(\.ts)?"/), [
    "components/Agreements.tsx",
  ]);
  assert.deepEqual(using(/tax_agreements/), [
    "components/Agreements.tsx",
    "lib/agreements.ts",
  ]);
  assert.deepEqual(using(/\.storage\b/), ["components/Agreements.tsx"]);
  assert.match(
    readFileSync(join(root, "components/Agreements.tsx"), "utf8"),
    /<Frame need="reviewer">/,
  );
  // The one page that draws it is at the reviewer desk.
  assert.deepEqual(using(/components\/Agreements"/), [
    "pages/review/agreements.astro",
  ]);
});
