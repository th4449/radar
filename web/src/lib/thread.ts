// One county's public records laid end to end: what was filed, by whom, in which process, and
// what the QPQ Tracker's study counts from the same company. Pure, so the tests run it as it is.
//
// The thread shows sequence and who appears where. It asserts no cause. A company's political
// giving is shown only where a record's company has the same name as a payer in the study.

import type { PublicAlert } from "./alerts.ts";
import {
  formedLine,
  stageLine as taxStage,
  tieLine,
  waterLine,
  type LobbyClient,
  type NewCompany,
  type TaxBreak,
  type WaterPetition,
} from "./context.ts";
import { SIGNAL_NAMES } from "./format.ts";
import { whoMeets, type Meeting } from "./meetings.ts";
import type { StudyMoney } from "./money.ts";

export interface Step {
  /** The day the record gives, as YYYY-MM-DD. */
  date: string;
  /** The process the record belongs to, in plain words. */
  process: string;
  /** The company or public body the record names, when the public record gives one. */
  who: string | null;
  what: string;
  /** Where a person can read the record. */
  url: string | null;
  /** Who publishes the record. */
  source: string;
}

export interface ThreadInput {
  alerts: PublicAlert[];
  meetings: Meeting[];
  taxBreaks: TaxBreak[];
  companies: NewCompany[];
  petitions: WaterPetition[];
}

/** Every public record for one county, newest first. */
export function threadSteps(input: ThreadInput, county: string): Step[] {
  const steps: Step[] = [];
  for (const a of input.alerts.filter((x) => x.county_fips === county)) {
    for (const s of a.sources) {
      steps.push({
        date: s.event_date.slice(0, 10),
        process: SIGNAL_NAMES[s.signal_type] ?? "Public record",
        who: null,
        what: `${a.headline}${s.reference ? ` (${s.reference})` : ""}`,
        url: s.page ?? s.url,
        source: s.source,
      });
    }
  }
  for (const m of input.meetings.filter((x) => x.county_fips === county)) {
    steps.push({
      date: m.meeting_date.slice(0, 10),
      process: "Public meeting",
      who: whoMeets(m.reference),
      what: `The agenda uses the words ${m.terms.map((t) => `"${t}"`).join(" and ")}.`,
      url: m.page,
      source: "The government's own agenda",
    });
  }
  for (const t of input.taxBreaks.filter((x) => x.county_fips === county)) {
    steps.push({
      date: t.first_posted,
      process: "School district tax limit (JETI)",
      who: t.agreement?.applicant ?? t.applicant,
      what: `${taxStage(t)}. ${t.district}.${t.agreement ? ` ${t.agreement.project_type}, ${t.agreement.investment} proposed.` : ""}`,
      url: t.page,
      source: "Texas Comptroller",
    });
  }
  for (const c of input.companies.filter((x) => x.county_fips === county)) {
    steps.push({
      date: c.charter_date,
      process: "Company formed",
      who: c.name,
      what: `${formedLine(c)} ${tieLine(c)}`,
      url: c.url,
      source: "Texas Comptroller, franchise taxpayers",
    });
  }
  for (const p of input.petitions.filter((x) => x.counties.includes(county))) {
    steps.push({
      date: p.filed,
      process: "Water service petition",
      who: p.petitioner,
      what: waterLine(p),
      url: p.page,
      source: "Public Utility Commission of Texas",
    });
  }
  return steps.sort(
    (a, b) =>
      b.date.localeCompare(a.date) || a.process.localeCompare(b.process),
  );
}

const LEGAL =
  /\b(LLC|L L C|LLP|LP|L P|INC|INCORPORATED|CORP|CORPORATION|CO|COMPANY|LTD|LIMITED)\b/g;

/** A name without capitals, punctuation or legal form, for comparing whole names only. */
export function nameKey(name: string): string {
  return name
    .toUpperCase()
    .replace(/&/g, " AND ")
    .replace(/[^A-Z0-9 ]/g, " ")
    .replace(LEGAL, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export interface Party {
  name: string;
  steps: Step[];
}

/** The companies and public bodies the county's records name, each with its records. */
export function partiesOf(steps: Step[]): Party[] {
  const byKey = new Map<string, Party>();
  for (const s of steps) {
    if (!s.who) continue;
    const key = nameKey(s.who);
    const party = byKey.get(key) ?? { name: s.who, steps: [] };
    party.steps.push(s);
    byKey.set(key, party);
  }
  return [...byKey.values()].sort((a, b) => a.name.localeCompare(b.name));
}

export interface MoneyThread {
  payer: string;
  /** What the study counts from this payer in the state, where the feed gives it. */
  amount: number | null;
  /** The study's largest recipients this payer gave to, with what it gave each. */
  recipients: {
    name: string;
    office: string | null;
    amount: number;
    url: string;
  }[];
}

/**
 * What the study counts from a company with exactly this name. Null when no payer has the
 * name: a project filed under a new company's name does not match its parent.
 */
export function moneyFor(
  name: string,
  study: StudyMoney | null,
): MoneyThread | null {
  if (!study) return null;
  const key = nameKey(name);
  const top = study.state.top_payers.find((p) => nameKey(p.name) === key);
  const recipients = study.recipients
    .map((r) => {
      const gave = r.payers.find((p) => nameKey(p.name) === key);
      return gave
        ? { name: r.name, office: r.office, amount: gave.amount, url: r.url }
        : null;
    })
    .filter((r): r is NonNullable<typeof r> => r !== null)
    .sort((a, b) => b.amount - a.amount);
  if (!top && recipients.length === 0) return null;
  const payer =
    top?.name ??
    study.recipients
      .flatMap((r) => r.payers)
      .find((p) => nameKey(p.name) === key)!.name;
  return { payer, amount: top?.amount ?? null, recipients };
}

/** The lobby registrations of a company with exactly this name, or null. */
export function lobbyFor(
  name: string,
  clients: LobbyClient[],
): LobbyClient | null {
  const key = nameKey(name);
  return clients.find((c) => nameKey(c.client) === key) ?? null;
}

/** How many kinds of process the county's records span, for the opening line. */
export function processCount(steps: Step[]): number {
  return new Set(steps.map((s) => s.process)).size;
}
