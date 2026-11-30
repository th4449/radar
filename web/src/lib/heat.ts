// How the heat map shades a county, and what it says when one is chosen. Kept apart from the
// map so it can be tested without a browser.

export interface CountyCount {
  county_fips: string;
  state: string;
  records: number;
}

/** The shade steps, lightest first. Each is used from its number of records up. */
export const HEAT_STEPS: [number, string][] = [
  [1, "#f3dcc4"],
  [2, "#e9b48c"],
  [4, "#d9825a"],
  [8, "#bb4a33"],
  [16, "#8c1d1d"],
];
export const NO_RECORDS = "#f6f3ec";
export const NOT_WATCHED = "#e9e6de";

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
  if (!watched) return `${name}. The radar does not watch this county yet.`;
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

export const MAP_NOTE =
  "Each county is shaded by how many public records the radar gathered there in the past twelve months: permits, filings, agendas and notices of the kind that come before a data center. A darker county is worth keeping an eye on. It does not mean a data center is coming.";
