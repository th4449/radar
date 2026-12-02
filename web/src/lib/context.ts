// Context for the maps and pages, as public.context_set() gives it. See pipeline/context.py.
// Pure functions only, so the tests run without the database.

export interface StoredCopy {
  document_id: number;
  url: string;
  retrieved_at: string;
  sha256: string;
}

export interface Plant {
  plant_id: number;
  name: string;
  owner: string;
  state: string;
  county: string;
  status: "operating" | "planned";
  mw: number;
  lat: number;
  lon: number;
  technology: string;
  year?: number | null;
  stage?: string;
}

export interface PlantSet {
  data_month: string;
  credit: string;
  plants: Plant[];
  sources: StoredCopy[];
}

export interface CountyDrought {
  fips: string;
  none: number;
  d0: number;
  d1: number;
  d2: number;
  d3: number;
  d4: number;
  worst: "D0" | "D1" | "D2" | "D3" | "D4" | null;
}

export interface DroughtSet {
  credit: string;
  states: Record<
    string,
    {
      map_date: string;
      valid_start: string;
      valid_end: string;
      counties: CountyDrought[];
    }
  >;
  sources: StoredCopy[];
}

export interface TaxBreak {
  number: string;
  district: string;
  applicant: string;
  county_fips: string | null;
  county: string | null;
  page: string;
  first_posted: string;
  last_posted: string;
  phases: string[];
  documents: { phase: string; name: string; posted: string; url: string }[];
  agreement: {
    /** The table's own name, which can add a phase: "TeraFab AI, LLC (Phase 2)". */
    applicant: string;
    project_type: string;
    investment: string;
    limitation: string;
    jobs: string;
    investment_dollars: number | null;
  } | null;
}

export interface TaxBreakSet {
  applications: TaxBreak[];
  unmatched_districts: string[];
  sources: StoredCopy[];
  built_at?: string;
}

// --- drought ------------------------------------------------------------------------------------

/** The Drought Monitor's own class colors, so the map reads like theirs. */
export const DROUGHT_CLASSES: [
  NonNullable<CountyDrought["worst"]>,
  string,
  string,
][] = [
  ["D0", "#ffff00", "Abnormally dry"],
  ["D1", "#fcd37f", "Moderate"],
  ["D2", "#ffaa00", "Severe"],
  ["D3", "#e60000", "Extreme"],
  ["D4", "#730000", "Exceptional"],
];
export const NO_DROUGHT = "#28465c";

/** 0 for none, 1 for D0 up to 5 for D4. */
export function droughtLevel(worst: CountyDrought["worst"]): number {
  return worst ? Number(worst.slice(1)) + 1 : 0;
}

export function droughtByCounty(set: DroughtSet): Map<string, CountyDrought> {
  const out = new Map<string, CountyDrought>();
  for (const s of Object.values(set.states))
    for (const c of s.counties) out.set(c.fips, c);
  return out;
}

/** "Severe drought covers 64 percent of the county." or "No drought this week." */
export function droughtLine(c: CountyDrought | undefined): string {
  if (!c) return "No drought figure for this county.";
  if (!c.worst) {
    return c.d0 > 0
      ? `${pct(c.d0)} of the county is abnormally dry or worse. No class covers half of it.`
      : "No drought this week.";
  }
  const key = c.worst.toLowerCase() as "d0" | "d1" | "d2" | "d3" | "d4";
  const name = DROUGHT_CLASSES.find(([k]) => k === c.worst)?.[2] ?? "";
  const words =
    c.worst === "D0" ? "Abnormally dry conditions or worse" : `${name} drought or worse`;
  const verb = c.worst === "D0" ? "cover" : "covers";
  return `${words} ${verb} ${pct(c[key])} of the county.`;
}

function pct(n: number): string {
  return `${n >= 99.5 ? 100 : Math.round(n)} percent`;
}

/** "Drought Monitor map for November 24, 2026. Data courtesy of NDMC." */
export function droughtCredit(set: DroughtSet, state: string): string {
  const s = set.states[state];
  const when = s ? ` for ${dayName(s.map_date)}` : "";
  return `Drought Monitor map${when}. ${set.credit}`;
}

// --- power plants -------------------------------------------------------------------------------

/** Plants smaller than this are counted but not drawn, so the map stays readable. */
export const MIN_PLANT_MW = 20;

/** The plants of one state as map points, leaving out those under the size given. */
export function plantFeatures(set: PlantSet, state: string, minMw = 0) {
  return {
    type: "FeatureCollection" as const,
    features: set.plants
      .filter((p) => p.state === state && p.mw >= minMw)
      .map((p) => ({
        type: "Feature" as const,
        id: p.plant_id * 2 + (p.status === "planned" ? 1 : 0),
        geometry: { type: "Point" as const, coordinates: [p.lon, p.lat] },
        properties: {
          name: p.name,
          owner: p.owner,
          county: p.county,
          status: p.status,
          mw: p.mw,
          technology: p.technology,
          year: p.year ?? null,
          stage: p.stage ?? null,
        },
      })),
  };
}

/** "1,200 MW natural gas fired combined cycle, planned for 2028, awaiting approvals." */
export function plantLine(p: {
  status: string;
  mw: number;
  technology: string;
  year?: number | null;
  stage?: string | null;
}): string {
  const size = `${Math.round(p.mw).toLocaleString("en-US")} MW`;
  const kind = p.technology.toLowerCase();
  if (p.status === "operating") return `${size} ${kind}, running.`;
  const when = p.year ? ` for ${p.year}` : "";
  const stage =
    p.stage && p.stage !== "mixed"
      ? `, ${p.stage}`
      : ", units at several stages";
  return `${size} ${kind}, planned${when}${stage}.`;
}

/** The two figures under the map: plants and megawatts in one state, by status. */
export function plantTotals(set: PlantSet, state: string) {
  let running = 0;
  let runningMw = 0;
  let planned = 0;
  let plannedMw = 0;
  for (const p of set.plants) {
    if (p.state !== state) continue;
    if (p.status === "operating") {
      running += 1;
      runningMw += p.mw;
    } else {
      planned += 1;
      plannedMw += p.mw;
    }
  }
  return { running, runningMw, planned, plannedMw };
}

// --- tax breaks ---------------------------------------------------------------------------------

/** Signed agreements first, largest investment first, then applications, newest first. */
export function sortTaxBreaks(apps: TaxBreak[]): TaxBreak[] {
  return [...apps].sort((a, b) => {
    if (!!a.agreement !== !!b.agreement) return a.agreement ? -1 : 1;
    if (a.agreement && b.agreement)
      return (
        (b.agreement.investment_dollars ?? 0) -
        (a.agreement.investment_dollars ?? 0)
      );
    return b.first_posted.localeCompare(a.first_posted);
  });
}

export function taxBreaksIn(apps: TaxBreak[], county?: string): TaxBreak[] {
  return county ? apps.filter((a) => a.county_fips === county) : apps;
}

/** Electric generation, by the agreement's project type or the applicant's own words. */
export function isPowerPlant(a: TaxBreak): boolean {
  const text =
    `${a.agreement?.project_type ?? ""} ${a.applicant}`.toLowerCase();
  return /electric power generation|peaker|energy center|generating|power llc|\bnrg\b/.test(
    text,
  );
}

/** Where an application stands, from the newest phase it has reached. */
export function stageOf(a: TaxBreak): string {
  const has = (p: string) => a.phases.some((x) => x.startsWith(p));
  if (has("Reporting")) return "Signed, reporting";
  if (has("Agreement")) return "Signed";
  if (a.documents.some((d) => /recommendation/i.test(d.name)))
    return "Recommended";
  return "Applied";
}

/** "Applied July 2026" or "Signed October 2024". */
export function stageLine(a: TaxBreak): string {
  const stage = stageOf(a);
  const first = (docs: TaxBreak["documents"]) => docs.map((d) => d.posted).sort()[0];
  const signed = first(a.documents.filter((d) => d.phase.startsWith("Agreement")));
  // A recommendation is dated by its own document, not by the application. December 2, 2026.
  const recommended = first(a.documents.filter((d) => /recommendation/i.test(d.name)));
  const date =
    stage === "Recommended"
      ? (recommended ?? a.first_posted)
      : stage.startsWith("Signed")
        ? (signed ?? a.first_posted)
        : a.first_posted;
  return `${stage}, ${monthYear(date)}`;
}

/** Total proposed investment in signed agreements, for the sentence above the list. An
 * agreement whose amount is still to be decided adds nothing: see `pricedCount`. */
export function signedTotal(apps: TaxBreak[]): number {
  return apps.reduce((s, a) => s + (a.agreement?.investment_dollars ?? 0), 0);
}

/** How many of these agreements give an amount, so the total can say what it covers. */
export function pricedCount(apps: TaxBreak[]): number {
  return apps.filter((a) => typeof a.agreement?.investment_dollars === "number").length;
}

/** "$155 billion", "$825 million". */
export function bigDollars(n: number): string {
  // The unit is chosen after rounding: $999.6 million is "$1 billion", not "$1000 million".
  const b = n / 1e9;
  if (Number(b.toFixed(1)) >= 1) {
    return `$${b >= 9.95 ? Math.round(b) : b.toFixed(1).replace(/\.0$/, "")} billion`;
  }
  if (n >= 0.5e6) return `$${Math.round(n / 1e6)} million`;
  return `$${Math.round(n).toLocaleString("en-US")}`;
}

// --- dates --------------------------------------------------------------------------------------

export function dayName(d: string): string {
  return new Date(`${d.slice(0, 10)}T12:00:00Z`).toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
    timeZone: "UTC",
  });
}

export function monthYear(d: string): string {
  return new Date(`${d.slice(0, 10)}T12:00:00Z`).toLocaleDateString("en-US", {
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
}

// --- new companies, lobby clients and water petitions -------------------------------------------

export interface NewCompany {
  number: string;
  name: string;
  charter_date: string;
  city: string | null;
  county_fips: string;
  county: string;
  how: "name" | "mailing";
  place: string | null;
  url: string;
  first_seen: string;
}

export interface NewCompanySet {
  since: string;
  companies: NewCompany[];
  by_month: Record<string, number>;
  total: number;
  sources: StoredCopy[];
}

/** "Its name holds Red Oak, in Ellis County." or "It mails from Weatherford, Parker County." */
export function tieLine(c: NewCompany): string {
  if (c.how === "mailing")
    return `It gives a mailing address in ${c.city ? `${c.city}, ` : ""}${c.county} County, which may be a lawyer's.`;
  return c.place
    ? `Its name holds ${c.place}, in ${c.county} County.`
    : `Its name holds ${c.county} County.`;
}

/** "Formed June 16, 2026." */
export function formedLine(c: NewCompany): string {
  return `Formed ${dayName(c.charter_date)}.`;
}

export interface LobbyClient {
  client: string;
  group: string;
  registrations: number;
  first_start: string | null;
  latest_start: string | null;
  new_this_year: boolean;
}

export interface LobbySet {
  year: number;
  list_url: string;
  clients: LobbyClient[];
  sources: StoredCopy[];
}

/** "3 registrations, the latest November 18, 2026. New this year." */
export function lobbyLine(c: LobbyClient): string {
  const n =
    c.registrations === 1
      ? "1 registration"
      : `${c.registrations} registrations`;
  const when = c.latest_start
    ? c.registrations === 1
      ? `, starting ${dayName(c.latest_start)}`
      : `, the latest starting ${dayName(c.latest_start)}`
    : "";
  return `${c.group}. ${n}${when}.${c.new_this_year ? " First time on the list since last year." : ""}`;
}

export function newLobbyClients(clients: LobbyClient[]): number {
  return clients.filter((c) => c.new_this_year).length;
}

export interface WaterPetition {
  docket: string;
  petitioner: string;
  case_style: string;
  counties: string[];
  term: string;
  filed: string;
  page: string;
}

export interface WaterSet {
  petitions: WaterPetition[];
  held_back: number;
  sources: StoredCopy[];
}

export function petitionsIn(set: WaterSet, county: string): WaterPetition[] {
  return set.petitions.filter((p) => p.counties.includes(county));
}

/** "Asks to take land out of a water utility's area by expedited release. Docket 60337, a
 * filing of November 2, 2026." */
export function waterLine(p: WaterPetition): string {
  const how =
    p.term === "expedited release"
      ? "Asks to take land out of a water utility's service area by expedited release"
      : "Asks to take land out of a water utility's service area";
  return `${how}. Docket ${p.docket}, a filing of ${dayName(p.filed)}.`;
}
