// The states the radar is set up for, by the two digits every county code in a state starts
// with. Which of them the site lists comes from places.json. Pure, so the tests run it.

export const STATE_PREFIX: Record<string, string> = {
  TX: "48",
  MI: "26",
  VA: "51",
};

/** "TX" for "48221". Undefined for a county of any other state. */
export function stateOfFips(fips: string): string | undefined {
  const prefix = fips.slice(0, 2);
  return Object.keys(STATE_PREFIX).find((s) => STATE_PREFIX[s] === prefix);
}

/** True when the county is in one of the states given. */
export function inStates(fips: string, states: string[]): boolean {
  const state = stateOfFips(fips);
  return state !== undefined && states.includes(state);
}

/** "Texas", "Texas or Michigan", "Texas, Michigan or Virginia". */
export function orList(names: string[]): string {
  return joined(names, "or");
}

/** "Texas", "Texas and Michigan", "Texas, Michigan and Virginia". */
export function andList(names: string[]): string {
  return joined(names, "and");
}

function joined(names: string[], word: string): string {
  if (names.length <= 1) return names.join("");
  return `${names.slice(0, -1).join(", ")} ${word} ${names[names.length - 1]}`;
}

/** A box around each state's counties, west, south, east, north. */
export const STATE_BOX: Record<string, [number, number, number, number]> = {
  TX: [-106.65, 25.84, -93.51, 36.5],
  MI: [-90.42, 41.7, -82.41, 48.31],
  // Loudoun and Prince William counties, the pilot.
  VA: [-78.0, 38.45, -77.2, 39.35],
};

/** One box around all the states given. */
export function boxAround(states: string[]): [number, number, number, number] {
  const boxes = states.map((s) => STATE_BOX[s]).filter(Boolean);
  return [
    Math.min(...boxes.map((b) => b[0])),
    Math.min(...boxes.map((b) => b[1])),
    Math.max(...boxes.map((b) => b[2])),
    Math.max(...boxes.map((b) => b[3])),
  ];
}
