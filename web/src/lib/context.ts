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
      ? `${pct(c.d0)} of the county is abnormally dry. No class covers half of it.`
      : "No drought this week.";
  }
  const key = c.worst.toLowerCase() as "d0" | "d1" | "d2" | "d3" | "d4";
  const name = DROUGHT_CLASSES.find(([k]) => k === c.worst)?.[2] ?? "";
  const words =
    c.worst === "D0" ? "Abnormally dry conditions" : `${name} drought or worse`;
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

// --- data centers that stand today --------------------------------------------------------------

/** A data center the IM3 atlas holds, from OpenStreetMap. Context, not a radar record. */
export interface BuiltPlace {
  /** The radar's own name for it, such as "va-3f9c2a71b0". The atlas gives none. It holds
   * while the map keeps the building where it is. Missing in a set built before ids. */
  id?: string;
  state: string;
  county: string | null;
  name: string | null;
  operator: string | null;
  sqft: number | null;
  kind: "point" | "building" | "campus";
  lon: number;
  lat: number;
}

export interface BuiltOutline {
  /** The id of the place it outlines, or its own when the atlas gives the outline no point. */
  id?: string;
  state: string;
  county: string | null;
  name: string | null;
  operator: string | null;
  sqft: number | null;
  kind: "building" | "campus";
  type: "Polygon" | "MultiPolygon";
  coordinates: unknown;
}

export interface BuiltSet {
  credit: string;
  license: string;
  license_url: string;
  atlas: string;
  places: BuiltPlace[];
  outlines: BuiltOutline[];
  sources: (StoredCopy & { file_last_modified?: string | null })[];
}

/** One state's data centers as map points. */
export function builtPoints(set: BuiltSet, state: string) {
  return {
    type: "FeatureCollection" as const,
    features: set.places
      .filter((p) => p.state === state)
      .map((p, i) => ({
        type: "Feature" as const,
        id: i,
        geometry: { type: "Point" as const, coordinates: [p.lon, p.lat] },
        properties: {
          dc: p.id ?? "",
          name: p.name,
          operator: p.operator,
          county: p.county,
          kind: p.kind,
          sqft: p.sqft,
        },
      })),
  };
}

/** One state's building and campus outlines. */
export function builtOutlines(set: BuiltSet, state: string) {
  return {
    type: "FeatureCollection" as const,
    features: set.outlines
      .filter((o) => o.state === state)
      .map((o, i) => ({
        type: "Feature" as const,
        id: i,
        geometry: { type: o.type, coordinates: o.coordinates },
        properties: {
          dc: o.id ?? "",
          name: o.name,
          operator: o.operator,
          county: o.county,
          kind: o.kind,
          sqft: o.sqft,
        },
      })),
  };
}

/** "Building of about 249,000 square feet." A campus's figure is its land, not its floors. */
export function builtLine(p: { kind: string; sqft: number | null }): string {
  if (p.kind === "point" || !p.sqft)
    return p.kind === "campus"
      ? "Mapped as a campus."
      : p.kind === "building"
        ? "Mapped as a building."
        : "Mapped as a single point, with no outline.";
  const size = (Math.round(p.sqft / 1000) * 1000).toLocaleString("en-US");
  return p.kind === "campus"
    ? `Campus outline of about ${size} square feet of land.`
    : `Building outline of about ${size} square feet.`;
}

export function builtTotals(set: BuiltSet, state: string) {
  const t = { buildings: 0, campuses: 0, points: 0 };
  for (const p of set.places) {
    if (p.state !== state) continue;
    if (p.kind === "building") t.buildings += 1;
    else if (p.kind === "campus") t.campuses += 1;
    else t.points += 1;
  }
  return t;
}

/** "377 buildings, 9 campuses and 6 single points". Kinds with none are left out. */
export function builtCount(t: {
  buildings: number;
  campuses: number;
  points: number;
}): string {
  const say = (n: number, one: string, many: string) =>
    `${n.toLocaleString("en-US")} ${n === 1 ? one : many}`;
  const parts = [
    t.buildings ? say(t.buildings, "building", "buildings") : "",
    t.campuses ? say(t.campuses, "campus", "campuses") : "",
    t.points ? say(t.points, "single point", "single points") : "",
  ].filter(Boolean);
  if (!parts.length) return "none mapped";
  if (parts.length === 1) return parts[0];
  return `${parts.slice(0, -1).join(", ")} and ${parts[parts.length - 1]}`;
}

export interface BuiltTally {
  buildings: number;
  campuses: number;
  points: number;
  /** Ground the building outlines cover, in square feet. Floors are not counted. */
  sqft: number;
  /** Buildings and single points by operator as the map spells it, most first. The row with
   * an empty name holds those the map gives no operator for, and comes last. */
  operators: { name: string; places: number; sqft: number }[];
  /** The same by county, most first. */
  counties: { name: string; places: number; sqft: number }[];
}

/** The built data centers of one state, or of one county in it by the atlas's county name. */
export function builtTally(
  set: BuiltSet,
  state: string,
  county?: string,
): BuiltTally {
  const t: BuiltTally = {
    buildings: 0,
    campuses: 0,
    points: 0,
    sqft: 0,
    operators: [],
    counties: [],
  };
  const by = (rows: BuiltTally["operators"], name: string, sqft: number) => {
    let row = rows.find((r) => r.name === name);
    if (!row) rows.push((row = { name, places: 0, sqft: 0 }));
    row.places += 1;
    row.sqft += sqft;
  };
  for (const p of set.places) {
    if (p.state !== state || (county !== undefined && p.county !== county))
      continue;
    if (p.kind === "campus") {
      // A campus is land around buildings that are counted on their own.
      t.campuses += 1;
      continue;
    }
    const sqft = p.kind === "building" ? (p.sqft ?? 0) : 0;
    if (p.kind === "building") t.buildings += 1;
    else t.points += 1;
    t.sqft += sqft;
    by(t.operators, p.operator ?? "", sqft);
    by(t.counties, p.county ?? "", sqft);
  }
  const order = (rows: BuiltTally["operators"]) =>
    rows.sort(
      (a, b) =>
        Number(!a.name) - Number(!b.name) ||
        b.places - a.places ||
        b.sqft - a.sqft ||
        a.name.localeCompare(b.name),
    );
  order(t.operators);
  order(t.counties);
  return t;
}

/** "31.2 million", "249,000". Square feet in words a reader can hold. */
export function roughly(n: number): string {
  if (n >= 999_500) {
    const m = n / 1_000_000;
    const said = m >= 99.95 ? String(Math.round(m)) : m.toFixed(1);
    return `${said.replace(/\.0$/, "")} million`;
  }
  return (Math.round(n / 1000) * 1000).toLocaleString("en-US");
}

/** "November 14, 2026", from the date the atlas's own file was last changed. */
export function builtAsOf(set: BuiltSet): string {
  const stamps = set.sources
    .map((s) => Date.parse(s.file_last_modified ?? ""))
    .filter((t) => !Number.isNaN(t));
  if (!stamps.length) return "";
  return new Date(Math.max(...stamps)).toLocaleDateString("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
    timeZone: "UTC",
  });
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
  const signed = a.documents
    .filter((d) => d.phase.startsWith("Agreement"))
    .map((d) => d.posted)
    .sort()[0];
  const date = signed ?? a.first_posted;
  return `${stageOf(a)}, ${monthYear(date)}`;
}

/** Total proposed investment in signed agreements, for the sentence above the list. */
export function signedTotal(apps: TaxBreak[]): number {
  return apps.reduce((s, a) => s + (a.agreement?.investment_dollars ?? 0), 0);
}

/** "$155 billion", "$825 million". */
export function bigDollars(n: number): string {
  if (n >= 1e9) {
    const b = n / 1e9;
    return `$${b >= 10 ? Math.round(b) : b.toFixed(1).replace(/\.0$/, "")} billion`;
  }
  return `$${Math.round(n / 1e6)} million`;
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
