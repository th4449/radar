// State tax agreements an agency released under a records request. Pure, so the tests run it
// as it is. On the owner's word of December 6, 2026 the agreements and their files are public:
// anyone reads the list through public.tax_agreement_list, and the reviewers' page reads the
// table itself. See db/migrations/20261206000001_public_tax_agreements.sql. They are
// reference records. They make no signal and count toward no site.
import { longDate } from "./format.ts";

export interface Agreement {
  id: number;
  county_fips: string | null;
  /** The form's own heading, such as "Colocation". */
  kind: string;
  /** The company as the agreement names it. */
  company: string;
  /** "2018-05-15", or "2013-08" when the file does not show the day. */
  dated: string;
  /** The floor in the agreement's own words. */
  capital_investment: string;
  new_jobs: number | null;
  performance_date: string;
  note: string;
  /** Where the released file is in the archive. Empty when this reader may not open it. */
  storage_path: string;
}

export interface CountyAgreements {
  fips: string | null;
  title: string;
  rows: Agreement[];
}

/** The columns asked for, with the file's place in the archive from its document. */
export const AGREEMENT_COLUMNS =
  "id, county_fips, kind, company, dated, capital_investment, new_jobs, performance_date, note, document:documents(storage_path)";

function text(value: unknown): string {
  return typeof value === "string" ? value : "";
}

/** The database's rows as the page uses them. A row that is not a row is left out. */
export function fromRows(data: unknown): Agreement[] {
  if (!Array.isArray(data)) return [];
  const found: Agreement[] = [];
  for (const raw of data) {
    if (!raw || typeof raw !== "object") continue;
    const row = raw as Record<string, unknown>;
    if (typeof row.id !== "number" || !text(row.company)) continue;
    const document = Array.isArray(row.document)
      ? row.document[0]
      : row.document;
    found.push({
      id: row.id,
      county_fips: text(row.county_fips) || null,
      kind: text(row.kind),
      company: text(row.company),
      dated: text(row.dated),
      capital_investment: text(row.capital_investment),
      new_jobs: typeof row.new_jobs === "number" ? row.new_jobs : null,
      performance_date: text(row.performance_date),
      note: text(row.note),
      storage_path:
        document && typeof document === "object"
          ? text((document as Record<string, unknown>).storage_path)
          : "",
    });
  }
  return found;
}

/** The public list's rows, which carry the file's place beside the terms. */
export function fromList(data: unknown): Agreement[] {
  if (!Array.isArray(data)) return [];
  return fromRows(
    data.map((raw) =>
      raw && typeof raw === "object"
        ? {
            ...(raw as Record<string, unknown>),
            document: {
              storage_path: (raw as Record<string, unknown>).storage_path,
            },
          }
        : raw,
    ),
  );
}

/** "May 15, 2018", or "August 2013" when the agreement's day is not known. */
export function datedLine(dated: string): string {
  if (/^\d{4}-\d{2}$/.test(dated))
    return longDate(`${dated}-01`).replace(" 1, ", " ");
  return longDate(dated);
}

/** "$150,000,000 and 50 new jobs": the floors the company agreed to. */
export function promised(
  a: Pick<Agreement, "capital_investment" | "new_jobs">,
): string {
  const jobs =
    a.new_jobs === null
      ? ""
      : `${a.new_jobs.toLocaleString("en-US")} new ${a.new_jobs === 1 ? "job" : "jobs"}`;
  return [a.capital_investment, jobs].filter(Boolean).join(" and ");
}

/** "33 files, dated 2011 to 2026." */
export function spanLine(rows: Pick<Agreement, "dated">[]): string {
  const years = rows
    .map((r) => r.dated.slice(0, 4))
    .filter((y) => /^\d{4}$/.test(y))
    .sort();
  const count = `${rows.length} ${rows.length === 1 ? "file" : "files"}`;
  if (!years.length) return `${count}.`;
  const first = years[0];
  const last = years[years.length - 1];
  return first === last
    ? `${count}, dated ${first}.`
    : `${count}, dated ${first} to ${last}.`;
}

/**
 * The agreements under the county each one names, in the state's own order of counties, oldest
 * first. Agreements that name no county come last. A county with none is left out.
 */
export function byCounty(
  rows: Agreement[],
  counties: { fips: string; name: string }[],
): CountyAgreements[] {
  const sorted = [...rows].sort(
    (a, b) =>
      a.dated.localeCompare(b.dated) || a.company.localeCompare(b.company),
  );
  const known = new Set(counties.map((c) => c.fips));
  const groups: CountyAgreements[] = counties.map((c) => ({
    fips: c.fips,
    title: `${c.name} County`,
    rows: sorted.filter((r) => r.county_fips === c.fips),
  }));
  groups.push({
    fips: null,
    title: "No county named",
    rows: sorted.filter((r) => !r.county_fips || !known.has(r.county_fips)),
  });
  return groups.filter((g) => g.rows.length > 0);
}
