// One built data center and what the radar holds about it: the records placed on its ground,
// the state tax agreements of the company that runs it, and what the QPQ Tracker's study counts
// from that company's family. Pure, so the tests run it as it is.
//
// Every tie here is made by a rule a reader can check, and the page shows the rule beside it.
//   A record is on a site when the place its public record gives falls inside the site's
//   outline. Within 500 meters it is nearby, with the distance, and is not assigned.
//   An agreement is tied to an operator in the county it names, when its company's name
//   begins with the operator's whole name or when config/company_ties.yaml gives a reason.
//   Money is the study's count for the operator's family, by the same list or the same name.
//
// A tie is not a signal. It counts toward no site and shades no county. The built data
// centers are OpenStreetMap's by way of the IM3 atlas, and the atlas names an operator and
// nobody else: no record here says who built one.

import type { Agreement } from "./agreements.ts";
import type { PublicAlert } from "./alerts.ts";
import { metersBetween, metersToOutline } from "./builtcheck.ts";
import {
  builtLine,
  type BuiltOutline,
  type BuiltPlace,
  type BuiltSet,
} from "./context.ts";
import { pointOf } from "./markers.ts";
import type { StudyMoney, StudyVote } from "./money.ts";
import { moneyFor, nameKey } from "./thread.ts";

/** How far from a site a record is listed as nearby. Past this it is not listed. */
export const NEARBY_M = 500;

export interface DataCenter {
  id: string;
  state: string;
  county: string | null;
  /**
   * Every county the atlas lists it under, the first being `county`. The atlas lists a campus
   * that crosses a county line once for each county, with the same outline.
   */
  counties: string[];
  name: string | null;
  operator: string | null;
  sqft: number | null;
  kind: BuiltPlace["kind"];
  lon: number;
  lat: number;
  outlines: BuiltOutline[];
}

/** "Medina County and Bexar County". */
export function countiesLine(counties: string[]): string {
  if (counties.length < 2) return counties[0] ?? "";
  return `${counties.slice(0, -1).join(", ")} and ${counties[counties.length - 1]}`;
}

function countiesOf(first: string | null, outlines: BuiltOutline[]): string[] {
  const all = [first, ...outlines.map((o) => o.county)];
  return [...new Set(all.filter((c): c is string => Boolean(c)))];
}

function middle(outlines: BuiltOutline[]): [number, number] {
  let w = Infinity;
  let s = Infinity;
  let e = -Infinity;
  let n = -Infinity;
  const walk = (value: unknown) => {
    if (!Array.isArray(value)) return;
    if (typeof value[0] === "number" && typeof value[1] === "number") {
      w = Math.min(w, value[0]);
      e = Math.max(e, value[0]);
      s = Math.min(s, value[1]);
      n = Math.max(n, value[1]);
    } else for (const part of value) walk(part);
  };
  for (const o of outlines) walk(o.coordinates);
  return [(w + e) / 2, (s + n) / 2];
}

/** The data center with this id, or null. A campus with no point of its own is found by its
 * outline. A set stored before ids were given finds nothing. */
export function dataCenter(set: BuiltSet, id: string): DataCenter | null {
  if (!id) return null;
  const outlines = set.outlines.filter((o) => o.id === id);
  const place = set.places.find((p) => p.id === id);
  if (place) {
    const { id: _, ...rest } = place;
    return { id, ...rest, counties: countiesOf(place.county, outlines), outlines };
  }
  if (!outlines.length) return null;
  const [lon, lat] = middle(outlines);
  const o = outlines[0];
  return {
    id,
    state: o.state,
    county: o.county,
    counties: countiesOf(o.county, outlines),
    name: o.name,
    operator: o.operator,
    sqft: o.sqft,
    kind: o.kind,
    lon,
    lat,
    outlines,
  };
}

export interface SiteRecords {
  /** Reviewed alerts whose record's place falls inside the outline. */
  on: PublicAlert[];
  /** Those within NEARBY_M of it, nearest first. Listed, not assigned. */
  near: { alert: PublicAlert; meters: number }[];
}

/** The reviewed alerts on a data center's ground and close to it. */
export function recordsFor(dc: DataCenter, alerts: PublicAlert[]): SiteRecords {
  const found: SiteRecords = { on: [], near: [] };
  for (const alert of alerts) {
    const at = alert.state === dc.state ? pointOf(alert) : null;
    if (!at) continue;
    const meters = dc.outlines.length
      ? Math.min(...dc.outlines.map((o) => metersToOutline(o, at[0], at[1])))
      : metersBetween([dc.lon, dc.lat], at);
    // A single point holds no ground, so a record at it is near it.
    if (meters === 0 && dc.outlines.length) found.on.push(alert);
    else if (meters <= NEARBY_M) found.near.push({ alert, meters });
  }
  found.near.sort((a, b) => a.meters - b.meters);
  return found;
}

/** "2 reviewed alerts are placed on this site and 1 within 500 meters." */
export function recordsLine(found: SiteRecords): string {
  const on = found.on.length;
  const near = found.near.length;
  if (!on && !near) return "No reviewed alert is placed on or near it.";
  const say = (n: number) =>
    n === 1 ? "1 reviewed alert is placed" : `${n} reviewed alerts are placed`;
  if (on && near)
    return `${say(on)} on this site and ${near} within ${NEARBY_M} meters.`;
  return on
    ? `${say(on)} on this site.`
    : `${say(near)} within ${NEARBY_M} meters.`;
}

export interface SiteAt {
  id: string;
  name: string | null;
  operator: string | null;
  kind: BuiltPlace["kind"];
  /** 0 when the spot is inside its outline. */
  meters: number;
}

/** The data centers a spot is on and those within NEARBY_M, nearest first, for the links an
 * alert's page gives. A building comes before the campus around it. */
export function sitesAt(
  set: BuiltSet,
  state: string,
  lon: number,
  lat: number,
): SiteAt[] {
  const byId = new Map<string, SiteAt>();
  const keep = (one: SiteAt) => {
    if (one.meters > NEARBY_M) return;
    const had = byId.get(one.id);
    if (!had || one.meters < had.meters) byId.set(one.id, one);
  };
  for (const o of set.outlines) {
    if (o.state !== state || !o.id) continue;
    keep({
      id: o.id,
      name: o.name,
      operator: o.operator,
      kind: o.kind,
      meters: metersToOutline(o, lon, lat),
    });
  }
  for (const p of set.places) {
    if (p.state !== state || !p.id || p.kind !== "point") continue;
    keep({
      id: p.id,
      name: p.name,
      operator: p.operator,
      kind: p.kind,
      meters: metersBetween([p.lon, p.lat], [lon, lat]),
    });
  }
  const rank = (k: string) => (k === "campus" ? 1 : 0);
  return [...byId.values()].sort(
    (a, b) => a.meters - b.meters || rank(a.kind) - rank(b.kind),
  );
}

/** The cross check against the atlas: does the alert's own headline or site name carry the
 * operator the atlas gives, as whole words? */
export function namesOperator(
  alert: Pick<PublicAlert, "headline" | "label">,
  operator: string | null,
): boolean {
  const want = operator ? nameKey(operator) : "";
  if (!want) return false;
  return [alert.headline, alert.label].some((text) =>
    ` ${nameKey(text)} `.includes(` ${want} `),
  );
}

/** The county's code, from the name the atlas writes: "Loudoun County". */
export function countyFipsOf(
  county: string | null,
  counties: { fips: string; name: string }[],
): string | null {
  if (!county) return null;
  const want = county.replace(/\s+County$/i, "").trim().toLowerCase();
  return counties.find((c) => c.name.toLowerCase() === want)?.fips ?? null;
}

interface TieRow {
  basis: string;
  says: string;
  url: string | null;
  checked_on: string;
}

/** config/company_ties.yaml as the site reads it. */
export interface Ties {
  operators: (TieRow & { company: string; operator: string })[];
  families: (TieRow & { operator: string; family: string })[];
}

export interface TiedAgreement {
  agreement: Agreement;
  /** Why it is listed: the names, a name in the released file's name, or a filing. */
  basis: "name" | "file_name" | "filing";
  says: string;
  url: string | null;
  /** False when the agreement names no county. */
  names_county: boolean;
}

/**
 * The agreements tied to an operator in a county. An agreement names a company and a county
 * and no building, so the same list stands for every data center the operator has there.
 */
export function agreementsFor(
  operator: string | null,
  countyFips: string | null,
  agreements: Agreement[],
  ties: Ties,
): TiedAgreement[] {
  const want = operator ? nameKey(operator) : "";
  if (!want || !countyFips) return [];
  const found: TiedAgreement[] = [];
  for (const agreement of agreements) {
    if (agreement.county_fips && agreement.county_fips !== countyFips) continue;
    const company = nameKey(agreement.company);
    const listed = ties.operators.find(
      (t) => nameKey(t.company) === company && nameKey(t.operator) === want,
    );
    const names_county = Boolean(agreement.county_fips);
    if (listed)
      found.push({
        agreement,
        basis: listed.basis === "filing" ? "filing" : "file_name",
        says: listed.says,
        url: listed.url,
        names_county,
      });
    else if (company === want || company.startsWith(`${want} `))
      found.push({ agreement, basis: "name", says: "", url: null, names_county });
  }
  return found.sort(
    (a, b) =>
      a.agreement.dated.localeCompare(b.agreement.dated) ||
      a.agreement.id - b.agreement.id,
  );
}

/** Why an agreement is listed on an operator's data centers, in words. */
export function tieReason(tie: TiedAgreement, operator: string): string {
  if (tie.basis === "name")
    return `Listed because the company's name begins with the operator's name, ${operator}. No filing was read that states whose company it is.`;
  if (tie.basis === "file_name")
    return `Listed because the state agency's name for the released file says “${tie.says}”. Nothing outside the release was read.`;
  return tie.says;
}

export interface OperatorMoney {
  /** The payer family as the study names it. */
  family: string;
  /** Why the operator is counted with the family, when their names differ. */
  reason: string | null;
  url: string | null;
  /** What the study counts from the family in the state, where the feed gives it. */
  amount: number | null;
  /** The study's largest recipients the family gave to, with their recorded votes. */
  recipients: {
    name: string;
    office: string | null;
    amount: number;
    url: string;
    votes: StudyVote[];
  }[];
}

/** What the study counts from an operator's family in the state, or null. */
export function moneyForOperator(
  operator: string | null,
  study: StudyMoney | null,
  ties: Ties,
): OperatorMoney | null {
  if (!operator || !study) return null;
  const want = nameKey(operator);
  const tie = ties.families.find((t) => nameKey(t.operator) === want);
  const found = moneyFor(tie?.family ?? operator, study);
  if (!found) return null;
  return {
    family: found.payer,
    reason: tie?.says ?? null,
    url: tie?.url ?? null,
    amount: found.amount,
    recipients: found.recipients.map((r) => ({
      ...r,
      votes:
        study.recipients.find((s) => s.url === r.url && s.name === r.name)
          ?.votes ?? [],
    })),
  };
}

const VOTE_WORDS: Record<StudyVote["position"], string> = {
  yea: "Yes",
  nay: "No",
  not_voting: "Did not vote",
  abstain: "Abstained",
  absent: "Absent",
  present: "Present",
};

export function voteWord(position: StudyVote["position"]): string {
  return VOTE_WORDS[position] ?? "";
}

/** "Voted yes on 20 and no on 8 of 28 recorded votes on the measures the study follows." */
export function voteCount(votes: StudyVote[]): string {
  const total = votes.length;
  if (!total) return "";
  const yes = votes.filter((v) => v.position === "yea").length;
  const no = votes.filter((v) => v.position === "nay").length;
  const of =
    total === 1
      ? "the 1 recorded vote"
      : `${total} recorded votes`;
  const tail = "on the measures the study follows.";
  if (!yes && !no)
    return `Did not vote yes or no on ${total === 1 ? of : `any of the ${of}`} ${tail}`;
  const said = [yes ? `yes on ${yes}` : "", no ? `no on ${no}` : ""]
    .filter(Boolean)
    .join(" and ");
  return total === 1
    ? `Voted ${yes ? "yes" : "no"} on ${of} ${tail}`
    : `Voted ${said} of ${of} ${tail}`;
}

/** The page's heading. The atlas often gives a building no name. */
export function titleOf(dc: {
  name: string | null;
  operator: string | null;
}): string {
  if (dc.name) return dc.name;
  return dc.operator
    ? `${dc.operator} data center`
    : "Data center the map does not name";
}

/** What the map's card says when a reader points at a data center. */
export function hoverLines(
  dc: {
    name: string | null;
    operator: string | null;
    county: string | null;
    counties?: string[];
    kind: string;
    sqft: number | null;
  },
  records: SiteRecords | null,
): { title: string; lines: string[] } {
  const where = dc.counties?.length ? countiesLine(dc.counties) : dc.county;
  const lines = [
    dc.operator
      ? `Operator on the map: ${dc.operator}.`
      : "The map names no operator.",
    [builtLine(dc), where ? `${where}.` : ""].filter(Boolean).join(" "),
  ];
  if (records && (records.on.length || records.near.length))
    lines.push(recordsLine(records));
  return { title: titleOf(dc), lines };
}
