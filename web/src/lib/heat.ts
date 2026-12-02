// How the heat map shades a county, and what it says when one is chosen. Kept apart from the
// map so it can be tested without a browser.

export interface CountyCount {
  county_fips: string;
  state: string;
  records: number;
}

/** The steps of the scale, fewest records first, in the colors of a weather radar's return:
 * green, yellow, orange, red, violet. Each is used from its number of records up. */
export const HEAT_STEPS: [number, string][] = [
  [1, "#36c27b"],
  [2, "#dccf3a"],
  [4, "#f2972c"],
  [8, "#e6432f"],
  [16, "#cf3aa6"],
];
/** A county the radar reads, with nothing gathered in the past year. */
export const NO_RECORDS = "#28465c";
/** A county the radar does not read yet. Close to the ground of the map. */
export const NOT_WATCHED = "#121b24";

/** The shade for a count. */
export function shade(records: number): string {
  let color = NO_RECORDS;
  for (const [from, c] of HEAT_STEPS) if (records >= from) color = c;
  return color;
}

/** "16 or more", "8 to 15", "1". */
export function stepLabel(i: number): string {
  const from = HEAT_STEPS[i][0];
  const next = HEAT_STEPS[i + 1]?.[0];
  if (next === undefined) return `${from} or more`;
  if (next - 1 === from) return String(from);
  return `${from} to ${next - 1}`;
}

/** What a chosen county says. Never that a data center is coming. */
export function countyLine(
  name: string,
  records: number,
  alerts: number,
  watched: boolean,
): string {
  if (!watched) return `${name}. The radar does not cover this county yet.`;
  const gathered =
    records === 0
      ? "No records gathered here in the past year."
      : `${records} ${records === 1 ? "record" : "records"} gathered here in the past year.`;
  const reviewed =
    alerts === 0
      ? ""
      : ` ${alerts} reviewed ${alerts === 1 ? "alert" : "alerts"}.`;
  return `${name}. ${gathered}${reviewed}`;
}

export interface MonthCount extends CountyCount {
  /** The first day of the month, as the database gives it: "2026-03-01". */
  month: string;
}

/** The months of the loop, oldest first: the twelve before this one, and this one. */
export function loopMonths(today: Date): string[] {
  const out: string[] = [];
  for (let back = 12; back >= 0; back--) {
    const d = new Date(
      Date.UTC(today.getUTCFullYear(), today.getUTCMonth() - back, 1),
    );
    out.push(d.toISOString().slice(0, 10));
  }
  return out;
}

/** Each county's records from the start of the loop through the given month. */
export function countsThrough(
  rows: MonthCount[],
  month: string,
): Map<string, number> {
  const out = new Map<string, number>();
  for (const r of rows)
    if (r.month <= month)
      out.set(r.county_fips, (out.get(r.county_fips) ?? 0) + r.records);
  return out;
}

/** "March 2026". */
export function monthName(month: string): string {
  return new Date(`${month}T12:00:00Z`).toLocaleDateString("en-US", {
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
}

export const MAP_NOTE =
  "Each county is shaded by how many public records the radar gathered there in the past twelve months: permits, filings, agendas and notices of the kind that come before a data center. The scale runs from green for one record to violet for sixteen or more. A county high on the scale is worth keeping an eye on. It does not mean a data center is coming.";
