// What a reviewer is told to check, and where to look.
//
// The file the radar fetched is often not one a person can read: a state's whole download, or
// the answer of a data service. Each signal already carries the handle that finds its record on
// a page made for reading. This module turns that into plain instructions.
//
// It imports nothing, so the tests run it as it is. It states what a record shows and never
// that a data center is planned (BUILD_PLAN.md section 12).

export interface GuideLink {
  label: string;
  href: string;
}

export interface Guide {
  /** How the record came to be here, and how much that is worth. Empty when no rule is recorded. */
  matched: string;
  /** Where the reviewer reads the record, in a sentence or two. */
  where: string;
  /** Pages made for reading. Only web addresses are ever made into links. */
  links: GuideLink[];
  /** What finds the record there: a tracking number, an item, a page. */
  find: string[];
  /** What to check once there. */
  check: string[];
  /** What would make the record something else. */
  otherwise: string[];
  /** True when the address the radar fetched is a file for a machine, not a page to read. */
  storedOnly: boolean;
}

export interface GuideSignal {
  signal_type: string;
  extracted: Record<string, unknown>;
}

export interface GuideSource {
  source_slug: string;
  url: string;
}

/** Asked of every record, whatever its kind. */
export const FOR_EVERY_RECORD: string[] = [
  "The record exists and says what is quoted here.",
  "It is about a data center, and not something that only uses the words.",
  "It is at this place, or it is a rule on data centers that a government is weighing.",
];

/**
 * The reviewer's three choices, as the form words them.
 *
 * A rule on data centers is accepted, not rejected. The first wording of Reject ended "or it
 * is something else", and an ordinance banning data centers was rejected on the strength of it.
 *
 * The first choice was worded with the stored value's own word until November 30, 2026, when
 * the owner said not to use it: it reads as if the radar had settled that a data center is
 * coming. The stored value is unchanged, since the database's rules read it.
 */
export const DECISION_CHOICES: ["confirm" | "reject" | "unsure", string][] = [
  [
    "confirm",
    "Accept. The record is real and is about data centers here. That includes a rule a government is weighing: a ban, a moratorium or a zoning change.",
  ],
  [
    "reject",
    "Reject. The record does not say this, or it is not about data centers. A rule on data centers is accepted, not rejected.",
  ],
  ["unsure", "Unsure. Leave it for another reviewer."],
];

const MONTHS = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
];

function web(url: unknown): string | null {
  return typeof url === "string" && /^https?:\/\/\S+$/i.test(url) ? url : null;
}

/** True when a person can open the address and read it. False for an archive or a data file. */
export function readable(url: unknown): boolean {
  const address = web(url);
  if (!address) return false;
  let parsed: URL;
  try {
    parsed = new URL(address);
  } catch {
    return false;
  }
  const host = parsed.hostname.toLowerCase();
  const path = parsed.pathname.toLowerCase();
  if (host.startsWith("webapi.") || host.startsWith("api.")) return false;
  if (/(^|\/)api(\/|$)/.test(path)) return false;
  return !/\.(zip|gz|tar|7z|csv|tsv|txt|json|xml|xlsx?|dbf|shp)$/.test(path);
}

function text(value: unknown): string {
  return typeof value === "string" ? value.trim() : "";
}

function record(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : {};
}

function day(value: unknown): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(text(value));
  if (!match) return "";
  const month = MONTHS[Number(match[2]) - 1];
  return month ? `${month} ${Number(match[3])}, ${match[1]}` : "";
}

/** The words a rule matched in one field of the record, if any rule did. */
function matched(extracted: Record<string, unknown>, field: string): string {
  const reasons = Array.isArray(extracted.reasons) ? extracted.reasons : [];
  for (const reason of reasons) {
    const r = record(reason);
    if (r.field === field) return text(r.term) || text(r.text);
  }
  return "";
}

function anyMatch(extracted: Record<string, unknown>): string {
  const reasons = Array.isArray(extracted.reasons) ? extracted.reasons : [];
  for (const reason of reasons) {
    const r = record(reason);
    const words = text(r.term) || text(r.text);
    if (words) return words;
  }
  return "";
}

type Basis = "words" | "listed" | "loose" | "code" | "";

interface Match {
  basis: Basis;
  words: string;
  field: string;
  centers: string[];
}

const BASIS_OF: Record<string, Basis> = {
  direct_term: "words",
  listed_company: "listed",
  listed_company_loose: "loose",
  project_code_name: "code",
  code_word: "code",
};
const BASIS_ORDER: Basis[] = ["words", "listed", "loose", "code"];

/** The strongest reason a record is here. A record made by several rules is read by its best. */
function matchOf(extracted: Record<string, unknown>): Match {
  const reasons = (Array.isArray(extracted.reasons) ? extracted.reasons : []).map(record);
  let best: Match = { basis: "", words: "", field: "", centers: [] };
  for (const reason of reasons) {
    const basis = BASIS_OF[text(reason.rule)] ?? "";
    if (!basis) continue;
    if (best.basis && BASIS_ORDER.indexOf(basis) >= BASIS_ORDER.indexOf(best.basis)) continue;
    const listed = Array.isArray(reason.listed_as) ? reason.listed_as.map(record) : [];
    best = {
      basis,
      words: text(reason.term) || text(reason.text),
      field: text(reason.field),
      centers: [...new Set(listed.map((l) => text(l.data_center)).filter(Boolean))],
    };
  }
  return best;
}

function and(parts: string[]): string {
  if (parts.length <= 1) return parts.join("");
  return `${parts.slice(0, -1).join(", ")} and ${parts[parts.length - 1]}`;
}

function matchedLine(match: Match): string {
  if (match.basis === "words") {
    return `The record itself uses the words "${match.words || "data center"}". That is the strongest kind of match.`;
  }
  if (match.basis === "listed" || match.basis === "loose") {
    const shown = match.centers.slice(0, 3);
    const more = match.centers.length > shown.length ? " and others" : "";
    const forWhat = shown.length ? ` for ${and(shown)}${more}` : "";
    const name =
      match.basis === "loose"
        ? "It is here because the owner's name is close to one on the Texas Comptroller's list of registered data centers. Check first that it is the same company."
        : "It is here because the owner is on the Texas Comptroller's list of registered data centers.";
    return `The record does not use the words "data center". ${name} The list names that company${forWhat}. That shows the company has a data center somewhere. It does not show that this record is about one. Accept only if the place, or another record, ties it to a data center.`;
  }
  if (match.basis === "code") {
    return `The record does not use the words "data center". It is here only because it uses "${match.words}". That alone says nothing about data centers. Reject it unless the record itself, or another record on this site, ties it to a data center. Choose Unsure if you cannot tell.`;
  }
  return "";
}

function pagesLine(extracted: Record<string, unknown>): string {
  const pages = Array.isArray(extracted.pages_with_terms)
    ? extracted.pages_with_terms.filter((n) => Number.isInteger(n) && (n as number) > 0)
    : [];
  const total = Number.isInteger(extracted.file_pages) ? (extracted.file_pages as number) : 0;
  if (extracted.pages_exact !== true || pages.length === 0) {
    return "The page is not known. Search the file for the words quoted here.";
  }
  const of = total > 0 ? ` of ${total}` : "";
  if (pages.length === 1) return `Page ${pages[0]}${of}`;
  if (pages.length === 2) return `Pages ${pages[0]} and ${pages[1]}${of}`;
  if (pages.length === 3) return `Pages ${pages[0]}, ${pages[1]} and ${pages[2]}${of}`;
  return `Pages ${pages.slice(0, 3).join(", ")} and others${of}`;
}

const AGENDA_OTHERWISE = [
  "The government is buying or moving its own computer services.",
  "The words are in a name, a list or a routine report, and no matter about a development or a rule is before the body.",
  "The item was pulled, or the meeting was canceled.",
];

function wellReport(extracted: Record<string, unknown>, source: GuideSource | undefined): Guide {
  const row = record(extracted.row);
  const raw = row.WellReportTrackingNumber;
  const number = /^\d{1,9}$/.test(String(raw ?? "")) ? String(raw) : "";
  const owner = matched(extracted, "owner");
  const match = matchOf(extracted);
  let first = "The words quoted here are on the report, in the field named above.";
  if (match.basis === "words" && owner) {
    first = `The owner's name on the report holds the words "${owner}". Read the whole name: the words can be part of a company's name.`;
  } else if (match.basis === "listed" || match.basis === "loose") {
    first = "The owner's name on the report is the company named above, and not another with a like name.";
  } else if (match.basis === "code") {
    first = `The words "${match.words}" are on the report${match.field ? `, in the ${match.field}` : ""}. Read what else that line says.`;
  }
  return {
    matched: matchedLine(match),
    where: number
      ? "Read the report on the Texas Water Development Board's viewer. The link opens it with this report's tracking number filled in. Press View Report. Do not use the download: it is every report in the state."
      : "Read the report on the Texas Water Development Board's site. Search its well reports by the tracking number in the table above. Do not use the download: it is every report in the state.",
    links: number
      ? [
          {
            label: "Open the board's viewer for this report",
            href: `https://www3.twdb.texas.gov/apps/waterdatainteractive/GetReports.aspx?Num=${number}&Type=SDR-Well`,
          },
        ]
      : [],
    find: number ? [`Tracking number ${number}`] : [text(extracted.reference)].filter(Boolean),
    check: [
      first,
      "The county, the address and the coordinates on the report are the ones in the table above, and they are this place.",
      "The proposed use and the type of work read as in the table above. Note what they say: a soil boring or a monitor well is work on the ground, and a supply well is water for use.",
      "The drilling dates read as in the table above.",
    ],
    otherwise: [
      match.basis === "code"
        ? "The code name is for a project that is not a data center."
        : match.basis === "listed" || match.basis === "loose"
          ? "The owner is a different company with a like name, or the well is for the company's other business."
          : "The owner is a company with the words in its name, and the well is somewhere else or for something else.",
      "The well serves a data center that is already built. The record is real, and it is not an early sign.",
      "The report on the viewer no longer reads this way. Reports are corrected after they are filed.",
    ],
    storedOnly: source ? !readable(source.url) : false,
  };
}

function agenda(extracted: Record<string, unknown>, source: GuideSource | undefined): Guide {
  const item = record(extracted.item);
  const page = web(extracted.page);
  const meeting = text(extracted.meeting);
  const body = text(extracted.body);
  const fromService = Object.keys(item).length > 0 || source?.source_slug.includes("legistar") === true;
  const rule = record(extracted.rule_making);
  const ruleWords = Array.isArray(rule.words) ? rule.words.filter((w) => typeof w === "string") : [];
  const ruleLine =
    ruleWords.length > 0
      ? `The record uses the word "${ruleWords[0]}". If the matter is a rule on data centers, such as a ban, a moratorium or a zoning change, accept it. A rule needs no place named.`
      : "";
  const words = anyMatch(extracted) || "the words quoted here";

  if (fromService) {
    const number = text(item.number).replace(/\.$/, "");
    const find = [
      body && meeting ? `${body}, ${meeting.replace(/^.*?,\s*/, "")}` : meeting || body,
      number ? `Item ${number}` : "",
      text(item.file) ? `File ${text(item.file)}` : "",
      text(item.type) ? `Listed as: ${text(item.type)}` : "",
    ].filter(Boolean);
    if (find.length === 0 && text(extracted.reference)) find.push(text(extracted.reference));
    return {
      matched: matchedLine(matchOf(extracted)),
      where: page
        ? "Read the meeting's own page on the government's site. Find the item by its number and file. Open the item to read its full title and any attachments."
        : "Read the meeting's own page on the government's site. Find the meeting by its body and date, then the item by its number and file.",
      links: page ? [{ label: "Open the meeting's page", href: page }] : [],
      find,
      check: [
        "The meeting is the one named: the body and the date.",
        `The item is on that agenda, and its title holds the words "${words}".`,
        "What the body is asked to do: hold a hearing, pass an ordinance, rezone land or approve an agreement.",
        "If the item has attachments, the place, the applicant and the acreage are usually in them.",
        ruleLine,
      ].filter(Boolean),
      otherwise: AGENDA_OTHERWISE,
      storedOnly: source ? !readable(source.url) : false,
    };
  }

  const file = source && readable(source.url) ? source.url : null;
  const links: GuideLink[] = [];
  if (file) links.push({ label: "Open the agenda file", href: file });
  if (page) links.push({ label: "Open the government's meetings page", href: page });
  const find = [meeting || text(extracted.reference), pagesLine(extracted)].filter(Boolean);
  if (extracted.ocr) {
    find.push(
      "The file is a scan. The words quoted here were read by machine and may be wrong: check them by eye.",
    );
  }
  return {
    matched: matchedLine(matchOf(extracted)),
    where: file
      ? "Read the agenda file the government posted. Go to the page named below and find the words quoted here."
      : "Read the agenda file on the government's meetings page. Find the meeting by its date, open its file and find the words quoted here.",
    links,
    find,
    check: [
      "The file is for the meeting named: the government and the date.",
      `The quoted words, with "${words}", are on that page.`,
      "What the item is: a hearing, an ordinance, a rezoning, an agreement or a briefing.",
      ruleLine,
    ].filter(Boolean),
    otherwise: [
      ...AGENDA_OTHERWISE.slice(0, 2),
      "The words sit in a table, a list of zoning districts or standing text, and not in an item.",
    ],
    storedOnly: source ? !readable(source.url) : false,
  };
}

function airPermit(extracted: Record<string, unknown>, source: GuideSource | undefined): Guide {
  const list = source && readable(source.url) ? source.url : null;
  const application = record(extracted.application);
  const applicationUrl = application.status === "read" ? web(application.url) : null;
  const links: GuideLink[] = [];
  if (list) links.push({ label: "Open the list", href: list });
  if (applicationUrl) links.push({ label: "Open the application file", href: applicationUrl });
  const asOf = day(extracted.list_data_updated);
  return {
    matched: matchedLine(matchOf(extracted)),
    where:
      "Read the agency's list of pending air permit applications. It is one long table. Find the row by its permit number, with the browser's find.",
    links,
    find: [text(extracted.reference), asOf ? `The list as of ${asOf}` : ""].filter(Boolean),
    check: [
      "The row is on the list, with the company and the permit number in the table above.",
      "The county and the site on the row are this place.",
      applicationUrl
        ? "The application file gives the same address, and states the business the permit is for."
        : "What the permit is for. The list does not say. The company's name is the only sign here.",
    ],
    otherwise: [
      "The company is on the list for a plant that is not a data center.",
      "The row has left the list: the permit was issued, withdrawn or denied.",
    ],
    storedOnly: source ? !readable(source.url) : false,
  };
}

const OTHER_KINDS: Record<string, { where: string; check: string[]; otherwise: string[] }> = {
  abatement_notice: {
    where: "Read the notice or the agreement the government posted.",
    check: [
      "The government, the company and the date read as they do here.",
      "The property the abatement covers is this place.",
      "What the notice says the abatement is for, in its own words.",
    ],
    otherwise: ["The abatement is for a plant or a warehouse that is not a data center."],
  },
  transmission_filing: {
    where: "Read the planning file the grid operator posted.",
    check: [
      "The project, the utility and the date read as they do here.",
      "The county or the substation named is this place.",
      "What load the file says the project serves, in its own words.",
    ],
    otherwise: ["The project serves general growth or another kind of load."],
  },
  commission_docket: {
    where: "Read the docket on the commission's site.",
    check: [
      "The docket number, the parties and the date read as they do here.",
      "The filing names this place, or a customer at it.",
    ],
    otherwise: ["The docket is about rates or rules in general, and names no place."],
  },
  stormwater_notice: {
    where: "Read the notice on the agency's site.",
    check: [
      "The operator, the site name and the date read as they do here.",
      "The address or the coordinates are this place.",
    ],
    otherwise: ["The notice is for construction that is not a data center."],
  },
  zoning_application: {
    where:
      "Open the county's own record for the case: its planning record page or its staff report.",
    check: [
      "The case number, its type and the date read as they do here.",
      "The county's record says the land is for a data center, in its own words.",
      "The case is still what this says: filed, pending or approved.",
    ],
    otherwise: [
      "The case names a data center only in passing, or is for another use.",
      "The county's list ties the case to a campus that is already built.",
    ],
  },
  entity_land_purchase: {
    where: "Read the deed or the appraisal district's record for the parcel.",
    check: [
      "The buyer and the date read as they do here.",
      "The parcel is this place.",
      "The buyer is the company named, and not another with a like name.",
    ],
    otherwise: ["The buyer holds land for another use, or is a different company."],
  },
};

function other(
  kind: string,
  extracted: Record<string, unknown>,
  source: GuideSource | undefined,
): Guide {
  const known = OTHER_KINDS[kind];
  const page = source && readable(source.url) ? source.url : null;
  return {
    matched: matchedLine(matchOf(extracted)),
    where: known?.where ?? "Read the source record on the site of the government that holds it.",
    links: page ? [{ label: "Open the record", href: page }] : [],
    find: [text(extracted.reference)].filter(Boolean),
    check: known?.check ?? FOR_EVERY_RECORD.slice(0, 2),
    otherwise: known?.otherwise ?? ["The record is about something that is not a data center."],
    storedOnly: source ? !readable(source.url) : false,
  };
}

/** What to check for one signal, and where. */
export function guideFor(signal: GuideSignal, source: GuideSource | undefined): Guide {
  const extracted = record(signal.extracted);
  if (signal.signal_type === "well_report") return wellReport(extracted, source);
  if (signal.signal_type === "agenda_keyword") return agenda(extracted, source);
  if (signal.signal_type === "air_permit") return airPermit(extracted, source);
  return other(signal.signal_type, extracted, source);
}

// --- the public alert page ----------------------------------------------------------------------

export interface PublicRecord {
  signal_type: string;
  reference: string | null;
  url: string;
  /** The page a person can read, where the record has one. */
  page?: string | null;
}

export interface PublicLink {
  label: string;
  href: string;
  /** What a reader should know about the link. Empty when it needs no remark. */
  note: string;
}

/** The link the public page gives for one source record. A page made for reading when one is known. */
export function publicLink(source: PublicRecord): PublicLink | null {
  if (source.signal_type === "well_report") {
    const number = /tracking number (\d{1,9})$/.exec(text(source.reference));
    if (number) {
      return {
        label: "Open this report on the board's viewer",
        href: `https://www3.twdb.texas.gov/apps/waterdatainteractive/GetReports.aspx?Num=${number[1]}&Type=SDR-Well`,
        note: "Press View Report there.",
      };
    }
  }
  const address = web(source.url);
  if (address && readable(address)) {
    return { label: "Open the record at its source", href: address, note: "" };
  }
  // What the radar fetched is a file for a program. The meeting's own page is the one to read.
  const page = web(source.page);
  if (page) {
    return {
      label: "Open the meeting's page",
      href: page,
      note: text(source.reference) ? "The reference above names the item to find there." : "",
    };
  }
  if (!address) return null;
  return {
    label: "Open the file the radar read",
    href: address,
    note: "It is a file for a program, not a page made for reading. The reference above finds the record on the government's own site.",
  };
}

// --- the alert's words --------------------------------------------------------------------------

/** Shown above the alert form. The first alerts were typed as if the fields were notes. */
export const PUBLIC_TEXT_WARNING =
  "This text is public. The headline and the body appear on the site, and in emails once sending is on, exactly as written. They are not a place for notes: a note for other reviewers goes with your decision. Say what the records say, and no more.";

export interface DraftSignal {
  signal_type: string;
  event_date: string;
  extracted: Record<string, unknown>;
}

function titled(value: string): string {
  return value === value.toUpperCase()
    ? value.toLowerCase().replace(/\b[a-z]/g, (c) => c.toUpperCase())
    : value;
}

/**
 * A first draft of an alert, made from the records and nothing else.
 *
 * It says who, how many, when and for what, in the records' own terms, and it says so when the
 * records do not use the words "data center". The administrator edits it. It is never published
 * by itself.
 */
export function draftAlert(signals: DraftSignal[]): { headline: string; body: string } {
  if (signals.length === 0) return { headline: "", body: "" };
  const sentences: string[] = [];
  let headline = "";

  const wells = signals.filter((s) => s.signal_type === "well_report");
  if (wells.length > 0) {
    const groups = new Map<string, { owner: string; use: string; city: string; date: string; n: number }>();
    for (const well of wells) {
      const row = record(record(well.extracted).row);
      const group = {
        owner: text(row.OwnerName),
        use: text(row.ProposedUse),
        city: titled(text(row.WellCity)),
        date: day(well.event_date),
      };
      // "Example, Inc." and "Example, Inc" are one owner. The first spelling seen is kept.
      const key = JSON.stringify({ ...group, owner: group.owner.toLowerCase().replace(/[.,\s]+/g, " ").trim() });
      const seen = groups.get(key);
      groups.set(key, seen ? { ...seen, n: seen.n + 1 } : { ...group, n: 1 });
    }
    for (const g of groups.values()) {
      const reports = g.n === 1 ? "1 Texas well report" : `${g.n} Texas well reports`;
      const names = g.n === 1 ? "names" : "name";
      sentences.push(
        `${reports}${g.date ? ` dated ${g.date}` : ""} ${names} ${g.owner || "an owner"} as the owner.`,
      );
      if (g.use) sentences.push(`Proposed use on the ${g.n === 1 ? "report" : "reports"}: ${g.use}.`);
      if (g.city) sentences.push(`City on the ${g.n === 1 ? "report" : "reports"}: ${g.city}.`);
    }
    const first = [...groups.values()][0];
    const owners = new Set(
      [...groups.values()].map((g) => g.owner.toLowerCase().replace(/[.,\s]+/g, " ").trim()),
    );
    const count = wells.length === 1 ? "1 well report" : `${wells.length} well reports`;
    const where = first.city ? ` in ${first.city}` : "";
    headline =
      owners.size === 1 && first.owner
        ? `${count}${where} ${wells.length === 1 ? "names" : "name"} ${first.owner} as owner`
        : `${count}${where}`;
    const match = matchOf(record(wells[0].extracted));
    const one = wells.length === 1;
    const noWords = `The ${one ? "report does" : "reports do"} not use the words "data center".`;
    if (match.basis === "listed" || match.basis === "loose") {
      const onList =
        match.basis === "loose"
          ? "The owner's name is close to one on the Texas Comptroller's list of registered data centers."
          : "The owner is on the Texas Comptroller's list of registered data centers.";
      sentences.push(
        `${noWords} ${onList} The ${one ? "report does" : "reports do"} not say what the ${one ? "well is" : "wells are"} for.`,
      );
    } else if (match.basis === "code") {
      sentences.push(
        `${noWords} ${one ? "It was" : "They were"} matched only on "${match.words}". No record here mentions data centers.`,
      );
    }
  }

  for (const agendaSignal of signals.filter((s) => s.signal_type === "agenda_keyword")) {
    const extracted = record(agendaSignal.extracted);
    const match = matchOf(extracted);
    const meeting = text(extracted.meeting) || text(extracted.reference);
    const snippets = (Array.isArray(extracted.snippets) ? extracted.snippets : []).filter(
      (snippet): snippet is string => typeof snippet === "string" && snippet.trim() !== "",
    );
    if (!headline) {
      headline =
        match.basis === "words"
          ? `Agenda of ${meeting} uses the words "${match.words || "data center"}"`
          : `Agenda of ${meeting}`;
    }
    sentences.push(`${text(extracted.reference) || meeting}.`);
    for (const snippet of snippets) sentences.push(`The agenda reads: "${snippet.trim()}"`);
    if (match.basis === "code") {
      sentences.push(
        `The agenda does not use the words "data center". It was matched only on "${match.words}". No record here mentions data centers.`,
      );
    }
  }
  if (signals.some((s) => s.signal_type === "agenda_keyword")) {
    sentences.push("An agenda shows what was listed. It does not show what was decided.");
  }

  for (const signal of signals) {
    if (signal.signal_type === "well_report" || signal.signal_type === "agenda_keyword") continue;
    const reference = text(record(signal.extracted).reference);
    const dated = day(signal.event_date);
    sentences.push(`${reference || "A record"}${dated ? `, dated ${dated}` : ""}.`);
    if (!headline) headline = reference || "A public record on this site";
  }

  return { headline, body: sentences.join(" ") };
}
