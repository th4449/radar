// What a reviewer is told to confirm, and where to look.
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
  /** Where the reviewer reads the record, in a sentence or two. */
  where: string;
  /** Pages made for reading. Only web addresses are ever made into links. */
  links: GuideLink[];
  /** What finds the record there: a tracking number, an item, a page. */
  find: string[];
  /** What to confirm once there. */
  confirm: string[];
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
 * A rule on data centers is confirmed, not rejected. The first wording of Reject ended "or it
 * is something else", and an ordinance banning data centers was rejected on the strength of it.
 */
export const DECISION_CHOICES: ["confirm" | "reject" | "unsure", string][] = [
  [
    "confirm",
    "Confirm. The record is real and is about data centers here. That includes a rule a government is weighing: a ban, a moratorium or a zoning change.",
  ],
  [
    "reject",
    "Reject. The record does not say this, or it is not about data centers. A rule on data centers is a confirm, not a reject.",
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
  const first = owner
    ? `The owner's name on the report holds the words "${owner}". Read the whole name: the words can be part of a company's name.`
    : "The words quoted here are on the report, in the field named above.";
  return {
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
    confirm: [
      first,
      "The county, the address and the coordinates on the report are the ones in the table above, and they are this place.",
      "The proposed use and the type of work read as in the table above. Note what they say: a soil boring or a monitor well is work on the ground, and a supply well is water for use.",
      "The drilling dates read as in the table above.",
    ],
    otherwise: [
      "The owner is a company with the words in its name, and the well is somewhere else or for something else.",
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
      ? `The record uses the word "${ruleWords[0]}". If the matter is a rule on data centers, such as a ban, a moratorium or a zoning change, confirm it. A rule needs no place named.`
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
      where: page
        ? "Read the meeting's own page on the government's site. Find the item by its number and file. Open the item to read its full title and any attachments."
        : "Read the meeting's own page on the government's site. Find the meeting by its body and date, then the item by its number and file.",
      links: page ? [{ label: "Open the meeting's page", href: page }] : [],
      find,
      confirm: [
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
    where: file
      ? "Read the agenda file the government posted. Go to the page named below and find the words quoted here."
      : "Read the agenda file on the government's meetings page. Find the meeting by its date, open its file and find the words quoted here.",
    links,
    find,
    confirm: [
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
    where:
      "Read the agency's list of pending air permit applications. It is one long table. Find the row by its permit number, with the browser's find.",
    links,
    find: [text(extracted.reference), asOf ? `The list as of ${asOf}` : ""].filter(Boolean),
    confirm: [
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

const OTHER_KINDS: Record<string, { where: string; confirm: string[]; otherwise: string[] }> = {
  abatement_notice: {
    where: "Read the notice or the agreement the government posted.",
    confirm: [
      "The government, the company and the date read as they do here.",
      "The property the abatement covers is this place.",
      "What the notice says the abatement is for, in its own words.",
    ],
    otherwise: ["The abatement is for a plant or a warehouse that is not a data center."],
  },
  transmission_filing: {
    where: "Read the planning file the grid operator posted.",
    confirm: [
      "The project, the utility and the date read as they do here.",
      "The county or the substation named is this place.",
      "What load the file says the project serves, in its own words.",
    ],
    otherwise: ["The project serves general growth or another kind of load."],
  },
  commission_docket: {
    where: "Read the docket on the commission's site.",
    confirm: [
      "The docket number, the parties and the date read as they do here.",
      "The filing names this place, or a customer at it.",
    ],
    otherwise: ["The docket is about rates or rules in general, and names no place."],
  },
  stormwater_notice: {
    where: "Read the notice on the agency's site.",
    confirm: [
      "The operator, the site name and the date read as they do here.",
      "The address or the coordinates are this place.",
    ],
    otherwise: ["The notice is for construction that is not a data center."],
  },
  entity_land_purchase: {
    where: "Read the deed or the appraisal district's record for the parcel.",
    confirm: [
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
    where: known?.where ?? "Read the source record on the site of the government that holds it.",
    links: page ? [{ label: "Open the record", href: page }] : [],
    find: [text(extracted.reference)].filter(Boolean),
    confirm: known?.confirm ?? FOR_EVERY_RECORD.slice(0, 2),
    otherwise: known?.otherwise ?? ["The record is about something that is not a data center."],
    storedOnly: source ? !readable(source.url) : false,
  };
}

/** What to confirm for one signal, and where. */
export function guideFor(signal: GuideSignal, source: GuideSource | undefined): Guide {
  const extracted = record(signal.extracted);
  if (signal.signal_type === "well_report") return wellReport(extracted, source);
  if (signal.signal_type === "agenda_keyword") return agenda(extracted, source);
  if (signal.signal_type === "air_permit") return airPermit(extracted, source);
  return other(signal.signal_type, extracted, source);
}
