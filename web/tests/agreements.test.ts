// State tax agreements on the reviewers' agreements page. See src/lib/agreements.ts.

import assert from "node:assert/strict";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import {
  byCounty,
  datedLine,
  fromList,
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

// On the owner's word of December 6, 2026 the agreements and their files are public. The
// database still gives the table to approved reviewers alone and gives everyone one list.
// These keep the site's code to that: one page reads the table, the public pages read the
// list, and one link opens a file.
test("the table is read by the reviewers' page alone, and the public pages read the list", () => {
  const root = new URL("../src/", import.meta.url).pathname;
  const sources = files(root).filter((f) => /\.(astro|tsx?)$/.test(f));
  const using = (pattern: RegExp) =>
    sources
      .filter((f) => pattern.test(readFileSync(f, "utf8")))
      .map((f) => f.slice(root.length))
      .sort();
  assert.deepEqual(using(/from\("tax_agreements"\)/), ["components/Agreements.tsx"]);
  assert.match(
    readFileSync(join(root, "components/Agreements.tsx"), "utf8"),
    /<Frame need="reviewer">/,
  );
  assert.deepEqual(using(/components\/Agreements"/), [
    "pages/review/agreements.astro",
  ]);
  assert.deepEqual(using(/tax_agreement_list/), [
    "lib/agreements.ts",
    "lib/agreementset.ts",
  ]);
  assert.deepEqual(using(/lib\/agreementset(\.ts)?"/), [
    "components/CountyAgreements.tsx",
    "components/DataCenterPage.tsx",
  ]);
});

test("one link opens an archive file, and only pages about agreements use it", () => {
  const root = new URL("../src/", import.meta.url).pathname;
  const sources = files(root).filter((f) => /\.(astro|tsx?)$/.test(f));
  const using = (pattern: RegExp) =>
    sources
      .filter((f) => pattern.test(readFileSync(f, "utf8")))
      .map((f) => f.slice(root.length))
      .sort();
  assert.deepEqual(using(/\.storage\b/), ["components/FileLink.tsx"]);
  assert.deepEqual(using(/<FileLink\b/), [
    "components/Agreements.tsx",
    "components/CountyAgreements.tsx",
    "components/DataCenterPage.tsx",
  ]);
  // Each gives it the place of an agreement's own file and nothing else.
  for (const file of using(/<FileLink\b/)) {
    const text = readFileSync(join(root, file), "utf8");
    const given = [...text.matchAll(/<FileLink\b[^>]*?path=\{([^}]+)\}/gs)].map(
      (m) => m[1],
    );
    assert.ok(given.length > 0, file);
    for (const path of given) assert.equal(path, "a.storage_path", file);
  }
});

test("the public list's rows read like the table's, with the file's place beside the terms", () => {
  const rows = fromList([
    {
      id: 21,
      state: "VA",
      county_fips: "51107",
      program: "Data center sales tax exemption",
      kind: "Landlord-tenant",
      company: "Equinix Operating Co., Inc.",
      dated: "2012-10-31",
      capital_investment: "$150,000,000",
      new_jobs: 50,
      performance_date: "December 31, 2014",
      note: "",
      storage_path: "va/agreements/21.pdf",
    },
    { id: 22, company: "Kept Back LLC", storage_path: null },
    "not a row",
  ]);
  assert.equal(rows.length, 2);
  assert.equal(rows[0].storage_path, "va/agreements/21.pdf");
  assert.equal(rows[0].county_fips, "51107");
  // A file kept for administrators comes with no place.
  assert.equal(rows[1].storage_path, "");
  assert.deepEqual(fromList(null), []);
});
