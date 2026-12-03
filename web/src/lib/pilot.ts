// The states the radar reads for reviewers only. A copy of config/, written by
// scripts/export_web_data.py. Only the reviewer desk imports this: tests/pilot.test.ts holds
// that. The database keeps the same states out of the public counts and refuses to publish an
// alert in one: db/migrations/20261203000002_held_states.sql.
import data from "./pilot.json" with { type: "json" };
import { stateName, whereLine, type StateInfo } from "./places.ts";

export const PILOT_STATES: StateInfo[] = data.states;

/** The held counties where the radar reads records today. */
export const PILOT_READ_FIPS: Set<string> = new Set(
  PILOT_STATES.flatMap((s) =>
    s.counties
      .filter((c) => s.read_counties.includes(c.name))
      .map((c) => c.fips),
  ),
);

export function pilotState(code: string): StateInfo | undefined {
  return PILOT_STATES.find((s) => s.code === code);
}

/** A state's name, public or held. */
export function stateNameAny(code: string): string {
  return pilotState(code)?.name ?? stateName(code);
}

/** "Loudoun County, Virginia", for a public state or a held one. */
export function whereLineAny(stateCode: string, fips: string): string {
  const held = pilotState(stateCode);
  const county = held?.counties.find((c) => c.fips === fips);
  return held && county
    ? `${county.name} County, ${held.name}`
    : whereLine(stateCode, fips);
}
