// The states, counties and record sources the site shows. A copy of config/, written by
// scripts/export_web_data.py and checked by tests/test_web_data.py.
import data from "./places.json" with { type: "json" };
import { andList, orList } from "./states.ts";

export interface County {
  fips: string;
  name: string;
  slug: string;
}

export interface StateInfo {
  code: string;
  name: string;
  slug: string;
  counties: County[];
  /** The names of the counties a source the radar reads today reaches. Empty when none is read. */
  read_counties: string[];
  /** What the radar reads where it reads only some counties: "local meeting agendas". */
  read_what: string;
}

export interface SourceInfo {
  id: string;
  name: string;
  state: string;
  url: string;
  /** daily, weekly, monthly, yearly, once or on_demand. */
  cadence: string;
  /** "read", or why not: "restricted" and "blocked" by the source, or "not_checked" yet. */
  status: string;
  /** The record type the Sources page groups by. */
  kind: string;
  publisher: string;
  /** What one record says. */
  record: string;
  /** What it cannot say. */
  cannot: string;
  /** True when the radar holds this source today: a collector reads it, or a person saves it. */
  read: boolean;
  /** True when a person saves the page or the record by hand and no program asks the site. */
  by_hand: boolean;
  /** True when an agency released the records to the organization and no site is asked. */
  released: boolean;
  use: string;
}

/** One government whose agendas the radar reads, with a page a person can read. */
export interface AgendaGovernment {
  government: string;
  counties: string[];
  /** "legistar": its Legistar calendar. "own_site": an agenda page on its own website. */
  how: "legistar" | "own_site";
  url: string;
  /** The boards whose agendas are on that page. Empty for a Legistar calendar, which has all. */
  bodies: string[];
}

export const STATES: StateInfo[] = data.states;
export const SOURCES: SourceInfo[] = data.sources;
/** The listed states by name: "Texas or Michigan" and "Texas and Michigan". */
export const STATES_OR = orList(STATES.map((s) => s.name));
export const STATES_AND = andList(STATES.map((s) => s.name));
export const SOURCE_KINDS: { id: string; name: string; about: string }[] =
  data.source_kinds;
/** County code to its page on Citizen Portal, an outside service the site links to and never
 * reads. Only pages a person opened and checked. See config/citizenportal_places.csv. */
export const TRANSCRIPTS: Record<string, string> = data.transcripts;
export const AGENDAS: Record<string, AgendaGovernment[]> =
  data.agendas as Record<string, AgendaGovernment[]>;

/** Where a source's link goes. A source the site lists itself is a page of the site. */
export function sourceLink(
  url: string,
  inSite: (path: string) => string,
): string {
  return url.startsWith("/") ? inSite(url) : url;
}

/** A state's agenda governments, grouped by county in name order. */
export function agendasByCounty(code: string): [string, AgendaGovernment[]][] {
  const groups = new Map<string, AgendaGovernment[]>();
  for (const row of AGENDAS[code] ?? []) {
    const county = row.counties[0];
    groups.set(county, [...(groups.get(county) ?? []), row]);
  }
  return [...groups.entries()].sort((a, b) => a[0].localeCompare(b[0]));
}

/** The counties where the radar reads records today. A state set up for more counties than it
 * reads, such as Michigan, counts only these. */
export const READ_FIPS: Set<string> = new Set(
  STATES.flatMap((s) =>
    s.counties
      .filter((c) => s.read_counties.includes(c.name))
      .map((c) => c.fips),
  ),
);

const BY_FIPS = new Map<string, { county: County; state: StateInfo }>();
for (const state of STATES) {
  for (const county of state.counties)
    BY_FIPS.set(county.fips, { county, state });
}

export function stateByCode(code: string): StateInfo | undefined {
  return STATES.find((s) => s.code === code);
}

export function stateName(code: string): string {
  return stateByCode(code)?.name ?? code;
}

/** "Hood County". A county the site has no page for is shown by its code. */
export function countyName(fips: string): string {
  const found = BY_FIPS.get(fips);
  return found ? `${found.county.name} County` : `County ${fips}`;
}

/** "Hood County, Texas" */
export function whereLine(stateCode: string, fips: string): string {
  return `${countyName(fips)}, ${stateName(stateCode)}`;
}

/** "/tx/hood/", or null for a county with no page. */
export function countyPath(fips: string): string | null {
  const found = BY_FIPS.get(fips);
  return found ? `/${found.state.slug}/${found.county.slug}/` : null;
}

/**
 * How much of a state the radar reads today, in a sentence.
 *
 * A state can be read in some of its counties only: Michigan was turned on with local agendas
 * in six counties of 83. The pages must say that, and not that the state is read.
 */
export function coverage(state: {
  name: string;
  counties: number;
  read: string[];
  /** The kind of record read where only some counties are. */
  what?: string;
}): string {
  const { name, counties, read, what = "local meeting agendas" } = state;
  if (read.length === 0) return `No ${name} record source is read yet.`;
  if (read.length >= counties)
    return `The radar reads records for ${counties} ${name} counties today.`;
  const named =
    read.length === 1
      ? read[0]
      : `${read.slice(0, -1).join(", ")} and ${read[read.length - 1]}`;
  const rest = counties - read.length;
  return `The radar reads ${what} in ${read.length} of ${counties} ${name} counties today: ${named}. It reads nothing in the other ${rest === 1 ? "one" : rest} yet.`;
}

/** The same, for one of the site's states. */
export function coverageOf(state: StateInfo): string {
  return coverage({
    name: state.name,
    counties: state.counties.length,
    read: state.read_counties,
    what: state.read_what,
  });
}

/** True when the radar reads a source in some of the state's counties and not in all. */
export function partlyRead(state: StateInfo): boolean {
  return (
    state.read_counties.length > 0 &&
    state.read_counties.length < state.counties.length
  );
}

/** True when at least one of the state's record sources is read by a collector today. */
export function stateIsRead(code: string): boolean {
  return SOURCES.some((s) => s.state === code && s.read);
}
