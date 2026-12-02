// What a reviewer is told to check, and where. Written first.
//
// The file the radar fetched is often not one a person can read: a state's whole download, or
// the answer of a data service. The reviewer needs the page made for reading, the handle that
// finds the record on it, and what to check once there.

import assert from "node:assert/strict";
import { test } from "node:test";
import { SIGNAL_NAMES } from "../src/lib/format.ts";
import {
  DECISION_CHOICES,
  draftAlert,
  FOR_EVERY_RECORD,
  guideFor,
  PUBLIC_TEXT_WARNING,
  publicLink,
  readable,
} from "../src/lib/guidance.ts";

const WELL = {
  signal_type: "well_report",
  extracted: {
    reference: "Texas well report tracking number 690590",
    reasons: [{ rule: "direct_term", field: "owner", term: "data center" }],
    row: { WellReportTrackingNumber: "690590", ProposedUse: "Environmental Soil Boring" },
  },
};
const WELL_SOURCE = {
  source_slug: "tx_twdb_well_reports",
  url: "https://www.twdb.texas.gov/groundwater/data/SDRDownload.zip",
};

const LEGISTAR = {
  signal_type: "agenda_keyword",
  extracted: {
    reference: "Example City Council, meeting of December 1, 2026, item 2, file JPH 26-003",
    body: "Example City Council",
    meeting: "Example, meeting of December 1, 2026",
    item: { number: "2.", file: "JPH 26-003", type: "Joint Public Hearing" },
    page: "https://example.legistar.com/MeetingDetail.aspx?LEGID=1&GID=2",
    reasons: [{ rule: "direct_term", field: "title", term: "data center" }],
    rule_making: { words: ["ordinance"] },
  },
};
const LEGISTAR_SOURCE = {
  source_slug: "tx_agendas_legistar",
  url: "https://webapi.legistar.com/v1/example/events/1?EventItems=1&AgendaNote=1",
};

const FILE = {
  signal_type: "agenda_keyword",
  extracted: {
    reference: "Example County, agenda for the meeting of November 11, 2026",
    meeting: "Example County, meeting of November 11, 2026",
    page: "https://www.example.gov/meetings.html",
    pages_with_terms: [92, 101],
    file_pages: 151,
    pages_exact: true,
    reasons: [{ rule: "direct_term", field: "text", term: "data center" }],
  },
};
const FILE_SOURCE = {
  source_slug: "tx_agendas_own_sites",
  url: "https://www.example.gov/agenda-2026-11-11.pdf",
};

const AIR = {
  signal_type: "air_permit",
  extracted: {
    reference: "TCEQ Title V permit 4951",
    list_data_updated: "2026-11-20",
    row: { PermitNumber: "4951" },
  },
};
const AIR_SOURCE = {
  source_slug: "tx_tceq_air_pending_legacy",
  url: "https://www.tceq.texas.gov/assets/public/permitting/air/reports/applications/titlev-pending-permits.html",
};

function everyLine(guide: ReturnType<typeof guideFor>): string[] {
  return [guide.where, ...guide.find, ...guide.check, ...guide.otherwise];
}

test("a file made for a machine is told apart from a page made for reading", () => {
  assert.equal(readable(WELL_SOURCE.url), false); // a whole state's download
  assert.equal(readable(LEGISTAR_SOURCE.url), false); // a data service's answer
  assert.equal(readable("https://data.example.gov/export.csv"), false);
  assert.equal(readable("https://example.gov/api/v1/items.json"), false);
  assert.equal(readable(FILE_SOURCE.url), true);
  assert.equal(readable(AIR_SOURCE.url), true);
  assert.equal(readable("javascript:alert(1)"), false);
  assert.equal(readable(""), false);
});

test("a well report points at the board's viewer for that one report, not at the download", () => {
  const guide = guideFor(WELL, WELL_SOURCE);
  assert.deepEqual(guide.links, [
    {
      label: "Open the board's viewer for this report",
      href: "https://www3.twdb.texas.gov/apps/waterdatainteractive/GetReports.aspx?Num=690590&Type=SDR-Well",
    },
  ]);
  assert.match(guide.where, /View Report/);
  assert.deepEqual(guide.find, ["Tracking number 690590"]);
  // The rule matched the owner's name, so that is the first thing to read.
  assert.match(guide.check[0], /owner/i);
  assert.match(guide.check[0], /data center/);
  assert.ok(guide.check.some((line) => /proposed use/i.test(line)));
  assert.ok(guide.check.some((line) => /county|address|coordinates/i.test(line)));
  assert.equal(guide.storedOnly, true);
});

test("a tracking number that is not a number makes no link", () => {
  for (const bad of ["690590&x=1", "<script>", "", null, undefined, "12 34"]) {
    const guide = guideFor(
      { ...WELL, extracted: { ...WELL.extracted, row: { WellReportTrackingNumber: bad } } },
      WELL_SOURCE,
    );
    assert.deepEqual(guide.links, []);
    assert.match(guide.where, /tracking number/i);
  }
});

test("an agenda read from a data service points at the meeting's own page and names the item", () => {
  const guide = guideFor(LEGISTAR, LEGISTAR_SOURCE);
  assert.deepEqual(guide.links, [
    { label: "Open the meeting's page", href: LEGISTAR.extracted.page },
  ]);
  assert.deepEqual(guide.find, [
    "Example City Council, meeting of December 1, 2026",
    "Item 2",
    "File JPH 26-003",
    "Listed as: Joint Public Hearing",
  ]);
  assert.ok(guide.check.some((line) => /title/i.test(line) && /data center/.test(line)));
  // The item is about a rule: the reviewer is told that a rule can be accepted too.
  assert.ok(guide.check.some((line) => /ordinance/.test(line)));
  assert.ok(guide.otherwise.some((line) => /its own/i.test(line)));
  assert.equal(guide.storedOnly, true);
});

test("an address that is not a web address is never made into a link", () => {
  const guide = guideFor(
    { ...LEGISTAR, extracted: { ...LEGISTAR.extracted, page: "javascript:alert(1)" } },
    LEGISTAR_SOURCE,
  );
  assert.deepEqual(guide.links, []);
});

test("an agenda file points at the file and at the pages the words are on", () => {
  const guide = guideFor(FILE, FILE_SOURCE);
  assert.deepEqual(guide.links, [
    { label: "Open the agenda file", href: FILE_SOURCE.url },
    { label: "Open the government's meetings page", href: FILE.extracted.page },
  ]);
  assert.deepEqual(guide.find, [
    "Example County, meeting of November 11, 2026",
    "Pages 92 and 101 of 151",
  ]);
  assert.ok(guide.check.some((line) => /quoted/i.test(line)));
  assert.equal(guide.storedOnly, false);
});

test("a scanned file and a file with no page numbers say so", () => {
  const scan = guideFor({ ...FILE, extracted: { ...FILE.extracted, ocr: { pages: 3 } } }, FILE_SOURCE);
  assert.ok(scan.find.some((line) => /scan/i.test(line) && /by eye/i.test(line)));
  const unknown = guideFor(
    { ...FILE, extracted: { ...FILE.extracted, pages_exact: false } },
    FILE_SOURCE,
  );
  assert.ok(unknown.find.some((line) => /search the file/i.test(line)));
});

test("an air permit points at the list and names the row", () => {
  const guide = guideFor(AIR, AIR_SOURCE);
  assert.deepEqual(guide.links, [{ label: "Open the list", href: AIR_SOURCE.url }]);
  assert.deepEqual(guide.find, ["TCEQ Title V permit 4951", "The list as of November 20, 2026"]);
  assert.ok(guide.otherwise.some((line) => /left the list/i.test(line)));
  assert.equal(guide.storedOnly, false);
});

test("an application file that was read is offered beside the list", () => {
  const guide = guideFor(
    {
      ...AIR,
      extracted: {
        ...AIR.extracted,
        application: { status: "read", url: "https://records.example.gov/file/123.pdf" },
      },
    },
    AIR_SOURCE,
  );
  assert.deepEqual(guide.links[1], {
    label: "Open the application file",
    href: "https://records.example.gov/file/123.pdf",
  });
});

test("every kind of signal the radar scores has guidance, and so does one it does not know", () => {
  for (const kind of [...Object.keys(SIGNAL_NAMES), "something_new"]) {
    const guide = guideFor(
      { signal_type: kind, extracted: { reference: "Record 7" } },
      { source_slug: "x", url: "https://example.gov/record/7" },
    );
    assert.ok(guide.where.length > 20, kind);
    assert.ok(guide.check.length >= 2, kind);
    assert.ok(guide.otherwise.length >= 1, kind);
    assert.ok(guide.find.includes("Record 7") || guide.find.length > 0, kind);
  }
});

test("a signal with nothing beside it still tells the reviewer what to do", () => {
  const guide = guideFor({ signal_type: "well_report", extracted: {} }, undefined);
  assert.deepEqual(guide.links, []);
  assert.ok(guide.check.length >= 2);
  assert.equal(guide.storedOnly, false);
});

test("the guidance never says a data center is planned", () => {
  // Section 12: the language of signals. A record is a sign, not an announcement.
  const samples = [
    guideFor(WELL, WELL_SOURCE),
    guideFor(LEGISTAR, LEGISTAR_SOURCE),
    guideFor(FILE, FILE_SOURCE),
    guideFor(AIR, AIR_SOURCE),
    ...Object.keys(SIGNAL_NAMES).map((kind) => guideFor({ signal_type: kind, extracted: {} }, undefined)),
  ];
  for (const line of [...samples.flatMap(everyLine), ...FOR_EVERY_RECORD]) {
    assert.doesNotMatch(line, /\bis planned\b|\bwill be built\b|\bis coming\b/i, line);
    assert.doesNotMatch(line, /[—–]/, line);
  }
});

test("three questions are asked of every record", () => {
  assert.equal(FOR_EVERY_RECORD.length, 3);
});

// --- the decision -------------------------------------------------------------------------------
// On November 30, 2026 the owner read an agenda with an ordinance banning data centers and
// chose Reject, because Reject said "or it is something else". A ban is a rule a government is
// weighing, which the radar accepts. The choices must say so.

function choice(value: string): string {
  const found = DECISION_CHOICES.find(([v]) => v === value);
  assert.ok(found, value);
  return found[1];
}

test("the three decisions are offered in order, under the values the database stores", () => {
  assert.deepEqual(DECISION_CHOICES.map(([value]) => value), ["confirm", "reject", "unsure"]);
});

test("the first choice says outright that a ban, a moratorium or a zoning change is accepted", () => {
  assert.match(choice("confirm"), /^Accept\./);
  for (const word of ["ban", "moratorium", "zoning change"]) {
    assert.match(choice("confirm"), new RegExp(`\\b${word}\\b`));
  }
});

test("reject is for a record that is wrong or not about data centers, and nothing vaguer", () => {
  assert.match(choice("reject"), /^Reject\./);
  assert.match(choice("reject"), /not about data centers/);
  assert.doesNotMatch(choice("reject"), /something else/i);
  // It tells the reviewer where a rule goes, since that is the mistake it once invited.
  assert.match(choice("reject"), /rule .* is accepted, not rejected/i);
});

test("an agenda item about a rule tells the reviewer a ban is accepted", () => {
  const guide = guideFor(LEGISTAR, LEGISTAR_SOURCE);
  const line = guide.check.find((l) => l.startsWith('The record uses the word "ordinance"'));
  assert.ok(line);
  assert.match(line, /\bban\b/);
  assert.match(line, /accept it/i);
});

// --- how a record was matched -------------------------------------------------------------------
// On November 30, 2026 two alerts were published on records that never mention data centers:
// one matched on a project code name, one on a code word. Three more rested only on a company
// being on the Comptroller's list. The guidance read the same for all of them. It must not.

const LISTED = {
  signal_type: "well_report",
  extracted: {
    reasons: [
      {
        rule: "listed_company",
        match: "the same name",
        listed_as: [
          { name: "Example Services Inc.", role: "owner", data_center: "EX1 Data Center" },
          { name: "Example Services Inc.", role: "operator", data_center: "EX1 Data Center" },
          { name: "Example Services Inc.", role: "owner", data_center: "EX2 Data Center" },
        ],
      },
    ],
    row: { WellReportTrackingNumber: "5", OwnerName: "Example Services, Inc." },
  },
};
const CODE = {
  signal_type: "well_report",
  extracted: {
    reasons: [{ rule: "project_code_name", field: "location description", term: "Project Kettle" }],
    row: { WellReportTrackingNumber: "6", OwnerName: "Example Development" },
  },
};

test("a record that uses the words says so, and that it is the strongest match", () => {
  assert.match(guideFor(WELL, WELL_SOURCE).matched, /uses the words "data center"/);
  assert.match(guideFor(WELL, WELL_SOURCE).matched, /strongest/);
});

test("a company on the Comptroller's list is not proof that this record is a data center", () => {
  const guide = guideFor(LISTED, WELL_SOURCE);
  assert.match(guide.matched, /does not use the words/);
  assert.match(guide.matched, /Comptroller/);
  assert.match(guide.matched, /EX1 Data Center and EX2 Data Center/);
  assert.match(guide.matched, /does not show that this record is about one/);
  assert.match(guide.check[0], /owner/i);
  assert.doesNotMatch(guide.check[0], /holds the words/);
  const loose = guideFor(
    { ...LISTED, extracted: { ...LISTED.extracted, reasons: [{ ...LISTED.extracted.reasons[0], rule: "listed_company_loose" }] } },
    WELL_SOURCE,
  );
  assert.match(loose.matched, /close to/);
  assert.match(loose.matched, /same company/);
});

test("a code name or a code word alone says nothing about data centers, and the reviewer is told", () => {
  const guide = guideFor(CODE, WELL_SOURCE);
  assert.match(guide.matched, /does not use the words/);
  assert.match(guide.matched, /"Project Kettle"/);
  assert.match(guide.matched, /says nothing about data centers/);
  assert.match(guide.matched, /Reject it unless/);
  assert.match(guide.check[0], /"Project Kettle"/);
  assert.match(guide.check[0], /location description/);
});

test("the strongest reason decides when a record has several", () => {
  const both = guideFor(
    { ...CODE, extracted: { ...CODE.extracted, reasons: [...CODE.extracted.reasons, ...WELL.extracted.reasons] } },
    WELL_SOURCE,
  );
  assert.match(both.matched, /uses the words "data center"/);
  assert.equal(guideFor({ signal_type: "well_report", extracted: {} }, undefined).matched, "");
});

// --- the public page's link to a record ---------------------------------------------------------

test("the public page links a well report to the board's viewer, not to the state's download", () => {
  assert.deepEqual(
    publicLink({
      signal_type: "well_report",
      reference: "Texas well report tracking number 726474",
      url: WELL_SOURCE.url,
    }),
    {
      label: "Open this report on the board's viewer",
      href: "https://www3.twdb.texas.gov/apps/waterdatainteractive/GetReports.aspx?Num=726474&Type=SDR-Well",
      note: "Press View Report there.",
    },
  );
});

test("the public page says so when all it can link is a file for a program", () => {
  const link = publicLink({ signal_type: "agenda_keyword", reference: "x", url: LEGISTAR_SOURCE.url });
  assert.equal(link?.href, LEGISTAR_SOURCE.url);
  assert.match(link!.label, /file the radar read/);
  assert.match(link!.note, /not a page made for reading/);
  assert.deepEqual(publicLink({ signal_type: "agenda_keyword", reference: null, url: FILE_SOURCE.url }), {
    label: "Open the record at its source",
    href: FILE_SOURCE.url,
    note: "",
  });
  assert.equal(publicLink({ signal_type: "agenda_keyword", reference: null, url: "javascript:x" }), null);
});

// --- the alert's words --------------------------------------------------------------------------
// The headline and body are public as typed. Six of the first eight read as a reviewer's notes.

test("the alert form is told plainly that its text is public", () => {
  assert.match(PUBLIC_TEXT_WARNING, /public/);
  assert.match(PUBLIC_TEXT_WARNING, /exactly as written/);
  assert.match(PUBLIC_TEXT_WARNING, /not .*notes/i);
});

test("a draft for well reports says who, how many, when and for what, and nothing more", () => {
  const draft = draftAlert([
    { signal_type: "well_report", event_date: "2026-05-04", extracted: { ...LISTED.extracted, row: { OwnerName: "Example Services, Inc.", ProposedUse: "Environmental Soil Boring", WellCity: "AMARILLO" } } },
    { signal_type: "well_report", event_date: "2026-05-04", extracted: { ...LISTED.extracted, row: { OwnerName: "Example Services, Inc.", ProposedUse: "Environmental Soil Boring", WellCity: "AMARILLO" } } },
  ]);
  assert.equal(draft.headline, "2 well reports in Amarillo name Example Services, Inc. as owner");
  assert.match(draft.body, /^2 Texas well reports dated May 4, 2026 name Example Services, Inc\. as the owner\./);
  assert.match(draft.body, /Proposed use on the reports: Environmental Soil Boring\./);
  assert.match(draft.body, /do not use the words "data center"/);
  assert.match(draft.body, /Comptroller's list of registered data centers/);
  assert.match(draft.body, /do not say what the wells are for/);
});

test("a draft for an agenda never quotes the record and says it shows no decision", () => {
  const draft = draftAlert([
    {
      signal_type: "agenda_keyword",
      event_date: "2026-11-11",
      extracted: {
        ...FILE.extracted,
        snippets: ["\u2026 adopt an ordinance banning all Data Center(s) from locating in Example. d. \u2026"],
      },
    },
  ]);
  assert.equal(draft.headline, 'Agenda of Example County, meeting of November 11, 2026 uses the words "data center"');
  // An agenda can name a person, and an unedited draft becomes the public alert.
  assert.doesNotMatch(draft.body, /banning all Data Center/);
  assert.doesNotMatch(draft.body, /The agenda reads/);
  assert.match(draft.body, /does not show what was decided/);
});

test("a draft for a record matched only on a code name warns against publishing it", () => {
  const draft = draftAlert([{ signal_type: "well_report", event_date: "2026-06-24", extracted: { ...CODE.extracted, row: { OwnerName: "Example Development", WellCity: "Austin" } } }]);
  assert.match(draft.body, /matched only on "Project Kettle"/);
  assert.match(draft.body, /No record here mentions data centers/);
});

test("no draft ever says a data center is planned, and an empty site drafts nothing", () => {
  assert.deepEqual(draftAlert([]), { headline: "", body: "" });
  for (const signals of [[WELL], [LISTED], [CODE], [LEGISTAR], [FILE], [AIR]]) {
    const draft = draftAlert(signals.map((s) => ({ ...s, event_date: "2026-01-02" })));
    assert.doesNotMatch(`${draft.headline} ${draft.body}`, /\bplanned\b|\bwill be built\b|\bis coming\b|[—–]/);
    assert.ok(draft.headline.length > 10);
  }
});

test("one owner spelled two ways is one owner, and one report is written as one", () => {
  const row = { ProposedUse: "Environmental Soil Boring", WellCity: "AMARILLO" };
  const two = draftAlert([
    { signal_type: "well_report", event_date: "2026-03-03", extracted: { ...LISTED.extracted, row: { ...row, OwnerName: "Example Services, Inc." } } },
    { signal_type: "well_report", event_date: "2026-03-03", extracted: { ...LISTED.extracted, row: { ...row, OwnerName: "Example Services, Inc" } } },
  ]);
  assert.equal(two.headline, "2 well reports in Amarillo name Example Services, Inc. as owner");
  assert.match(two.body, /^2 Texas well reports dated March 3, 2026 name Example Services, Inc\. as the owner\./);

  const loose = draftAlert([
    {
      signal_type: "well_report",
      event_date: "2026-07-16",
      extracted: {
        reasons: [{ rule: "listed_company_loose", listed_as: [{ name: "Example LLC", role: "owner", data_center: "EX" }] }],
        row: { OwnerName: "Example Bosque LLC", ProposedUse: "Public Supply", WellCity: "Clifton" },
      },
    },
  ]);
  assert.match(loose.body, /The report does not use the words "data center"\./);
  assert.match(loose.body, /The owner's name is close to one on the Texas Comptroller's list/);
  assert.match(loose.body, /The report does not say what the well is for\./);
  assert.doesNotMatch(loose.body, /The owner is on the/);
});

test("what would make a well report something else follows how it was matched", () => {
  assert.match(guideFor(WELL, WELL_SOURCE).otherwise[0], /words in its name/);
  assert.match(guideFor(LISTED, WELL_SOURCE).otherwise[0], /different company/);
  assert.match(guideFor(CODE, WELL_SOURCE).otherwise[0], /code name .* not a data center/);
  for (const sample of [LISTED, CODE]) {
    assert.ok(!guideFor(sample, WELL_SOURCE).otherwise.some((line) => /words in its name/.test(line)));
  }
});

// --- a page a person can read, on the public alert ----------------------------------------------
// On November 30, 2026 the owner opened a public alert's source link and got a data service's
// raw answer. The meeting's own page is kept with the record, and is the link the public gets.

test("the public page links the meeting's own page when the record has one", () => {
  const link = publicLink({
    signal_type: "agenda_keyword",
    reference: "Example City Council, meeting of December 1, 2026, item 2, file JPH 26-003",
    url: LEGISTAR_SOURCE.url,
    page: LEGISTAR.extracted.page,
  });
  assert.deepEqual(link, {
    label: "Open the meeting's page",
    href: LEGISTAR.extracted.page,
    note: "The reference above names the item to find there.",
  });
});

test("an agenda file is still the link when the file itself can be read", () => {
  const link = publicLink({ signal_type: "agenda_keyword", reference: "x", url: FILE_SOURCE.url, page: FILE.extracted.page });
  assert.equal(link?.href, FILE_SOURCE.url);
  assert.equal(link?.label, "Open the record at its source");
});

test("a page that is not a web address is not linked, and an old record with none reads as before", () => {
  const bad = publicLink({ signal_type: "agenda_keyword", reference: "x", url: LEGISTAR_SOURCE.url, page: "javascript:alert(1)" });
  assert.equal(bad?.href, LEGISTAR_SOURCE.url);
  const none = publicLink({ signal_type: "agenda_keyword", reference: "x", url: LEGISTAR_SOURCE.url, page: null });
  assert.match(none!.label, /file the radar read/);
});
