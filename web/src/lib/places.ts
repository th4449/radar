// The states, counties, record sources and scoring numbers the site shows. A copy of config/, written by
// scripts/export_web_data.py and checked by tests/test_web_data.py.
import data from "./places.json" with { type: "json" };
import type { ScoringInfo } from "./scorekey";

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
}

export interface SourceInfo {
  name: string;
  state: string;
  url: string;
  /** True when the radar holds this source today: a collector reads it, or a person saves it. */
  read: boolean;
  /** True when a person saves the page or the record by hand and no program asks the site. */
  by_hand: boolean;
  use: string;
}

export const STATES: StateInfo[] = data.states;
export const SOURCES: SourceInfo[] = data.sources;
/** The scoring numbers, for the key beside a site's score on the reviewer's page. */
export const SCORING: ScoringInfo = data.scoring;

const BY_FIPS = new Map<string, { county: County; state: StateInfo }>();
for (const state of STATES) {
  for (const county of state.counties) BY_FIPS.set(county.fips, { county, state });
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
export function coverage(state: { name: string; counties: number; read: string[] }): string {
  const { name, counties, read } = state;
  if (read.length === 0) return `No ${name} record source is read yet.`;
  if (read.length >= counties) return `The radar reads records for ${counties} ${name} counties today.`;
  const named =
    read.length === 1 ? read[0] : `${read.slice(0, -1).join(", ")} and ${read[read.length - 1]}`;
  return `The radar reads local meeting agendas in ${read.length} of ${counties} ${name} counties today: ${named}. It reads nothing in the other ${counties - read.length} yet.`;
}

/** The same, for one of the site's states. */
export function coverageOf(state: StateInfo): string {
  return coverage({ name: state.name, counties: state.counties.length, read: state.read_counties });
}

/** True when the radar reads a source in some of the state's counties and not in all. */
export function partlyRead(state: StateInfo): boolean {
  return state.read_counties.length > 0 && state.read_counties.length < state.counties.length;
}

/** True when at least one of the state's record sources is read by a collector today. */
export function stateIsRead(code: string): boolean {
  return SOURCES.some((s) => s.state === code && s.read);
}
