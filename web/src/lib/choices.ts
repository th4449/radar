// What a subscriber chooses, and the rules the forms keep. The database keeps the same rules:
// see db/migrations/20261120000006_public_site.sql.
import { STATES } from "./places.ts";
import { STATE_PREFIX } from "./states.ts";

export type Frequency = "weekly" | "each";

export interface Choices {
  states: string[];
  /** County codes. Empty means every county in the selected states. */
  counties: string[];
  frequency: Frequency;
  /** A ZIP sign-up: the ZIP and how many miles beyond it. The counties are the ones they reach. */
  zip?: string | null;
  miles?: number | null;
}

export const DEFAULT_CHOICES: Choices = {
  states: [],
  counties: [],
  frequency: "weekly",
  // A new sign-up starts with the ZIP form. "" is a ZIP not yet typed.
  zip: "",
  miles: 25,
};

/** The miles the form offers and the database accepts. See lib/geo.ts. */
const MILES = [0, 10, 25, 50, 100];

const PREFIX = STATE_PREFIX;

/** Drop counties whose state is no longer selected. The database refuses them. */
export function fitCounties(choices: Choices): Choices {
  // A ZIP's counties are the ones its miles reach, in whichever state they fall.
  if (choices.zip != null) return choices;
  const prefixes = choices.states.map((s) => PREFIX[s]);
  return {
    ...choices,
    counties: choices.counties.filter((fips) =>
      prefixes.includes(fips.slice(0, 2)),
    ),
  };
}

/** The columns to write. No county list is stored as null, never as an empty list. */
export function toRow(choices: Choices): {
  states: string[];
  county_fips: string[] | null;
  frequency: Frequency;
  zip: string | null;
  radius_miles: number | null;
} {
  const fitted = fitCounties(choices);
  const order = STATES.map((s) => s.code);
  const byZip =
    Boolean(fitted.zip) && fitted.miles != null && fitted.counties.length > 0;
  return {
    states: order.filter((code) => fitted.states.includes(code)),
    county_fips: fitted.counties.length ? [...fitted.counties].sort() : null,
    frequency: fitted.frequency,
    zip: byZip ? fitted.zip! : null,
    radius_miles: byZip ? fitted.miles! : null,
  };
}

export function fromRow(row: {
  states: string[];
  county_fips: string[] | null;
  frequency: Frequency;
  zip?: string | null;
  radius_miles?: number | null;
}): Choices {
  return {
    states: row.states,
    counties: row.county_fips ?? [],
    frequency: row.frequency,
    zip: row.zip ?? null,
    miles: row.radius_miles ?? null,
  };
}

/** In plain words, what the person will get. */
export function describe(choices: Choices): string {
  const fitted = fitCounties(choices);
  if (fitted.zip && fitted.miles != null && fitted.counties.length) {
    const how =
      fitted.frequency === "each"
        ? "An email for each alert"
        : "A weekly digest";
    const where =
      fitted.miles === 0
        ? `alerts in the county ZIP ${fitted.zip} is in`
        : `alerts within ${fitted.miles} miles of ZIP ${fitted.zip}`;
    return `${how}: ${where}.`;
  }
  const parts = STATES.filter((s) => fitted.states.includes(s.code)).map(
    (state) => {
      const picked = state.counties.filter((c) =>
        fitted.counties.includes(c.fips),
      );
      if (picked.length === 0) return `all of ${state.name}`;
      return `${picked.map((c) => c.name).join(", ")} in ${state.name}`;
    },
  );
  if (parts.length === 0) return "";
  const how =
    fitted.frequency === "each" ? "An email for each alert" : "A weekly digest";
  return `${how}: ${parts.join(" and ")}.`;
}

// --- choices kept in the browser between the form and the emailed link -------------------------

export interface Pending {
  email: string;
  choices: Choices;
  at: number;
}

export const PENDING_KEY = "radar.pending-subscription";
const DAY_MS = 24 * 60 * 60 * 1000;

/** The choices made on the form, if they were made for this address within the last day. */
export function pendingFor(
  raw: string | null,
  email: string,
  now: number,
): Choices | null {
  if (!raw) return null;
  let found: Pending;
  try {
    found = JSON.parse(raw) as Pending;
  } catch {
    return null;
  }
  if (!found || typeof found.email !== "string" || typeof found.at !== "number")
    return null;
  if (found.email.trim().toLowerCase() !== email.trim().toLowerCase())
    return null;
  if (now - found.at > DAY_MS || now < found.at) return null;
  const c = found.choices;
  if (!c || !Array.isArray(c.states) || !Array.isArray(c.counties)) return null;
  const states = c.states.filter((s) => s in PREFIX);
  if (states.length === 0) return null;
  const zipOk =
    typeof c.zip === "string" &&
    /^\d{5}$/.test(c.zip) &&
    MILES.includes(Number(c.miles));
  return fitCounties({
    states,
    counties: c.counties.filter((f) => /^\d{5}$/.test(String(f))),
    frequency: c.frequency === "each" ? "each" : "weekly",
    zip: zipOk ? (c.zip as string) : null,
    miles: zipOk ? Number(c.miles) : null,
  });
}

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

/** The token from an unsubscribe link, or null if it is not one. */
export function tokenFrom(search: string): string | null {
  const token = new URLSearchParams(search).get("token");
  return token && UUID.test(token) ? token : null;
}

/** A whole number id from a page address such as ?id=12, or null. */
export function idFrom(search: string, key: string): number | null {
  const value = new URLSearchParams(search).get(key);
  return value && /^\d{1,12}$/.test(value) ? Number(value) : null;
}
