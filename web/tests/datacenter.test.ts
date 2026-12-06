import assert from "node:assert/strict";
import { test } from "node:test";
import type { Agreement } from "../src/lib/agreements.ts";
import type { PublicAlert } from "../src/lib/alerts.ts";
import type { BuiltOutline, BuiltPlace, BuiltSet } from "../src/lib/context.ts";
import {
  NEARBY_M,
  type Ties,
  agreementsFor,
  countiesLine,
  countyFipsOf,
  dataCenter,
  hoverLines,
  moneyForOperator,
  namesOperator,
  recordsFor,
  recordsLine,
  sitesAt,
  titleOf,
  tieReason,
  voteCount,
  voteWord,
} from "../src/lib/datacenter.ts";
import type { StudyMoney } from "../src/lib/money.ts";
import ties from "../src/lib/ties.json" with { type: "json" };

// A square about 110 meters on a side, with its southwest corner at the given spot.
function square(lon: number, lat: number): number[][][] {
  const e = lon + 0.00128;
  const n = lat + 0.001;
  return [[[lon, lat], [e, lat], [e, n], [lon, n], [lon, lat]]];
}

const SW: [number, number] = [-77.45, 39.02];
const MIDDLE: [number, number] = [-77.44936, 39.0205];

function place(over: Partial<BuiltPlace>): BuiltPlace {
  return {
    id: "va-aaaaaaaaaa",
    state: "VA",
    county: "Loudoun County",
    name: "DC21",
    operator: "Equinix",
    sqft: 249_000,
    kind: "building",
    lon: MIDDLE[0],
    lat: MIDDLE[1],
    ...over,
  };
}

function outline(over: Partial<BuiltOutline>): BuiltOutline {
  return {
    id: "va-aaaaaaaaaa",
    state: "VA",
    county: "Loudoun County",
    name: "DC21",
    operator: "Equinix",
    sqft: 249_000,
    kind: "building",
    type: "Polygon",
    coordinates: square(...SW),
    ...over,
  };
}

function built(places: BuiltPlace[], outlines: BuiltOutline[]): BuiltSet {
  return {
    credit: "© OpenStreetMap contributors",
    license: "Open Database License (ODbL) 1.0",
    license_url: "https://opendatacommons.org/licenses/odbl/1-0/",
    atlas: "https://immm-sfa.github.io/datacenter-atlas/",
    places,
    outlines,
    sources: [],
  };
}

function alert(id: number, at: [number, number] | null, over: Partial<PublicAlert> = {}): PublicAlert {
  return {
    alert_id: id,
    site_id: id,
    headline: `Alert ${id}`,
    body: "",
    published_at: "2026-12-01T00:00:00Z",
    confirmed_by_count: 1,
    status: "confirmed",
    state: "VA",
    county_fips: "51107",
    label: `Site ${id}`,
    geometry: at ? { type: "Point", coordinates: at } : null,
    sources: [],
    study_payers: [],
    ...over,
  };
}

function agreement(id: number, company: string, over: Partial<Agreement> = {}): Agreement {
  return {
    id,
    county_fips: "51107",
    kind: "Colocation",
    company,
    dated: "2022-06-28",
    capital_investment: "$150,000,000",
    new_jobs: 50,
    performance_date: "July 31, 2027",
    note: "",
    storage_path: `va/agreements/${id}.pdf`,
    ...over,
  };
}

// About 90 meters of longitude at this latitude is 0.00104 degrees.
const east = (meters: number): [number, number] => [
  SW[0] + 0.00128 + (meters / 90) * 0.00104,
  MIDDLE[1],
];

test("a data center is found by its id, with every outline that carries the id", () => {
  const set = built([place({})], [outline({}), outline({ id: "va-bbbbbbbbbb" })]);
  const dc = dataCenter(set, "va-aaaaaaaaaa");
  assert.ok(dc);
  assert.equal(dc.name, "DC21");
  assert.equal(dc.outlines.length, 1);
  assert.equal(dataCenter(set, "va-zzzzzzzzzz"), null);
  assert.equal(dataCenter(set, ""), null);
});

test("a campus the atlas gives no point is found by its outline's own id", () => {
  const set = built(
    [],
    [outline({ id: "va-cccccccccc", kind: "campus", name: "Ashburn Campus" })],
  );
  const dc = dataCenter(set, "va-cccccccccc");
  assert.ok(dc);
  assert.equal(dc.kind, "campus");
  // Its place is the middle of its outline.
  assert.ok(Math.abs(dc.lon - MIDDLE[0]) < 1e-4 && Math.abs(dc.lat - MIDDLE[1]) < 1e-4);
});

test("a set stored before ids finds nothing and breaks nothing", () => {
  const set = built([place({ id: undefined })], [outline({ id: undefined })]);
  assert.equal(dataCenter(set, "va-aaaaaaaaaa"), null);
});

test("a record whose place is inside the outline is on the site", () => {
  const dc = dataCenter(built([place({})], [outline({})]), "va-aaaaaaaaaa")!;
  const found = recordsFor(dc, [alert(1, MIDDLE), alert(2, east(2000))]);
  assert.deepEqual(found.on.map((a) => a.alert_id), [1]);
  assert.deepEqual(found.near, []);
});

test("a record within 500 meters is nearby, with its distance, and is not on the site", () => {
  const dc = dataCenter(built([place({})], [outline({})]), "va-aaaaaaaaaa")!;
  const found = recordsFor(dc, [
    alert(1, east(400)),
    alert(2, east(100)),
    alert(3, east(NEARBY_M + 60)),
  ]);
  assert.deepEqual(found.on, []);
  assert.deepEqual(found.near.map((n) => n.alert.alert_id), [2, 1]);
  assert.ok(found.near[0].meters > 80 && found.near[0].meters < 120);
});

test("a record with no place, or in another state, is tied to nothing", () => {
  const dc = dataCenter(built([place({})], [outline({})]), "va-aaaaaaaaaa")!;
  const found = recordsFor(dc, [alert(1, null), alert(2, MIDDLE, { state: "TX" })]);
  assert.deepEqual(found, { on: [], near: [] });
});

test("a single point has no outline, so a record can only be near it", () => {
  const dc = dataCenter(
    built([place({ kind: "point" })], []),
    "va-aaaaaaaaaa",
  )!;
  const found = recordsFor(dc, [alert(1, MIDDLE)]);
  assert.deepEqual(found.on, []);
  assert.equal(found.near.length, 1);
});

test("the count of records is said plainly", () => {
  const a = alert(1, MIDDLE);
  assert.equal(recordsLine({ on: [], near: [] }), "No reviewed alert is placed on or near it.");
  assert.equal(recordsLine({ on: [a], near: [] }), "1 reviewed alert is placed on this site.");
  assert.equal(
    recordsLine({ on: [a, a], near: [{ alert: a, meters: 90 }] }),
    "2 reviewed alerts are placed on this site and 1 within 500 meters.",
  );
  assert.equal(
    recordsLine({ on: [], near: [{ alert: a, meters: 90 }, { alert: a, meters: 200 }] }),
    "2 reviewed alerts are placed within 500 meters.",
  );
});

test("the data centers at a spot: the one it is on, then those within 500 meters", () => {
  const set = built(
    [place({}), place({ id: "va-bbbbbbbbbb", name: "DC2", lon: east(300)[0] + 0.0006 })],
    [
      outline({}),
      outline({ id: "va-bbbbbbbbbb", name: "DC2", coordinates: square(east(300)[0], SW[1]) }),
      outline({ id: "va-dddddddddd", name: "Far", coordinates: square(-77.3, 39.02) }),
    ],
  );
  const found = sitesAt(set, "VA", ...MIDDLE);
  assert.deepEqual(found.map((f) => [f.id, f.meters === 0]), [
    ["va-aaaaaaaaaa", true],
    ["va-bbbbbbbbbb", false],
  ]);
  assert.deepEqual(sitesAt(set, "TX", ...MIDDLE), []);
});

test("the cross check: does the record name the operator the atlas gives", () => {
  assert.equal(namesOperator(alert(1, MIDDLE, { label: "Equinix Ashburn East" }), "Equinix"), true);
  assert.equal(namesOperator(alert(1, MIDDLE, { headline: "equinix, inc. files a site plan" }), "Equinix"), true);
  // A whole name only: "Visa" is not in "Advisable".
  assert.equal(namesOperator(alert(1, MIDDLE, { label: "Advisable Park" }), "Visa"), false);
  assert.equal(namesOperator(alert(1, MIDDLE, { label: "Relocation Drive" }), "Amazon Web Services"), false);
  assert.equal(namesOperator(alert(1, MIDDLE), null), false);
});

test("a county's code is found from the name the atlas writes", () => {
  const counties = [
    { fips: "51107", name: "Loudoun" },
    { fips: "51153", name: "Prince William" },
  ];
  assert.equal(countyFipsOf("Loudoun County", counties), "51107");
  assert.equal(countyFipsOf("Prince William", counties), "51153");
  assert.equal(countyFipsOf("Fairfax County", counties), null);
  assert.equal(countyFipsOf(null, counties), null);
});

const NO_TIES: Ties = { operators: [], families: [] };

test("an agreement whose company name begins with the operator's whole name is tied by name", () => {
  const rows = [
    agreement(1, "Equinix Operating Co., Inc."),
    agreement(2, "Digital Realty Trust, L.P."),
    agreement(3, "Equinox Holdings LLC"),
  ];
  const found = agreementsFor("Equinix", "51107", rows, NO_TIES);
  assert.deepEqual(found.map((t) => [t.agreement.id, t.basis]), [[1, "name"]]);
  assert.equal(
    tieReason(found[0], "Equinix"),
    "Listed because the company's name begins with the operator's name, Equinix. No filing was read that states whose company it is.",
  );
});

test("a name tie is on whole words: Digital Realty is not Digital Carver", () => {
  const rows = [
    agreement(1, "Digital Carver Dulles 6, LLC"),
    agreement(2, "Digital Gold Venture, LLC"),
    agreement(3, "Digital Realty Trust, LP"),
    agreement(4, "NTT Global Data Centers VA10, LLC"),
  ];
  assert.deepEqual(
    agreementsFor("Digital Realty", "51107", rows, NO_TIES).map((t) => t.agreement.id),
    [3],
  );
  assert.deepEqual(
    agreementsFor("NTT", "51107", rows, NO_TIES).map((t) => t.agreement.id),
    [4],
  );
  // The operator's name is never tied to a shorter company name.
  assert.deepEqual(agreementsFor("NTT Global Data Centers Americas", "51107", rows, NO_TIES), []);
});

test("an agreement is tied only in the county it names", () => {
  const rows = [
    agreement(1, "Microsoft Corporation", { county_fips: "51107" }),
    agreement(2, "Microsoft Corporation", { county_fips: "51153" }),
  ];
  assert.deepEqual(
    agreementsFor("Microsoft", "51153", rows, NO_TIES).map((t) => t.agreement.id),
    [2],
  );
  assert.deepEqual(agreementsFor("Microsoft", null, rows, NO_TIES), []);
  assert.deepEqual(agreementsFor(null, "51107", rows, NO_TIES), []);
});

test("an agreement that names no county is listed and says so", () => {
  const rows = [agreement(48, "Visa U.S.A. Inc.", { county_fips: null })];
  const found = agreementsFor("Visa", "51107", rows, NO_TIES);
  assert.equal(found.length, 1);
  assert.equal(found[0].names_county, false);
});

test("a tie on the list gives the list's reason and its filing", () => {
  const rows = [
    agreement(45, "Vadata, Inc."),
    agreement(41, "Intergate.Ashburn I LLC"),
    agreement(29, "Nova Mango Farms LLC"),
  ];
  const aws = agreementsFor("Amazon Web Services", "51107", rows, ties as Ties);
  assert.deepEqual(aws.map((t) => [t.agreement.id, t.basis]), [[45, "filing"]]);
  assert.match(tieReason(aws[0], "Amazon Web Services"), /State Corporation Commission/);
  assert.match(aws[0].url ?? "", /^https:\/\/www\.scc\.virginia\.gov\//);
  const sabey = agreementsFor("Sabey Data Centers", "51107", rows, ties as Ties);
  assert.deepEqual(sabey.map((t) => t.agreement.id), [41]);
  assert.equal(
    tieReason(sabey[0], "Sabey Data Centers"),
    "Listed because the state agency's name for the released file says “Sabey”. Nothing outside the release was read.",
  );
  assert.equal(sabey[0].url, null);
});

// Every company the released agreements name, with the county each names. The ties the page
// makes from them are written out here, so a new rule or a new line on the list shows up as a
// change to read.
const RELEASED: [string, string | null][] = [
  ["Abteen Interests LLC", "51153"],
  ["Aligned Energy Data Centers (Ashburn), LLC", "51107"],
  ["Ashburn Data Property Owner, L.P.", "51107"],
  ["Cashvad Ventures LLC", "51153"],
  ["Cirrascale Cloud Services, LLC", "51107"],
  ["Cologix US, Inc.", "51107"],
  ["Compass Datacenters IAD I, LLC", "51107"],
  ["COPT DC-6, LLC", "51153"],
  ["CyrusOne LLC", "51107"],
  ["Cyxtera Communications, LLC", "51107"],
  ["Darab Ventures Six LLC", "51107"],
  ["Digital Carver Brickyard, LLC", "51153"],
  ["Digital Carver Dulles 6, LLC", "51107"],
  ["Digital Carver Dulles 8, LLC", "51107"],
  ["Digital Carver Dulles 9, LLC", "51107"],
  ["Digital Gold Venture, LLC", "51107"],
  ["Digital Gold Venture, LLC", "51153"],
  ["Digital Realty Trust, L.P.", "51107"],
  ["Digital Realty Trust, LP", "51153"],
  ["DuPont Fabros Technology, L.P., also known as DuPont Fabros Technology of Virginia, LP", "51107"],
  ["EdgeCore Internet Real Estate 1, LLC", "51107"],
  ["Equinix Operating Co., Inc.", "51107"],
  ["GCDC Purchaser Phase 1 LLC", "51153"],
  ["GCDC Purchaser Phase 2 LLC", "51153"],
  ["Infomart Ashburn, LLC", "51107"],
  ["Intergate.Ashburn I LLC", "51107"],
  ["Iron Mountain Information Management, LLC", "51153"],
  ["Iskandar Ventures LLC", "51107"],
  ["Jamshid Ventures LLC", "51107"],
  ["Latisys-Ashburn, LLC", "51107"],
  ["Loudoun Technology Partners, LLC", "51107"],
  ["Manuchehr Ventures LLC", "51153"],
  ["Microsoft Corporation", "51107"],
  ["Microsoft Corporation", "51153"],
  ["Nova 1 Owner, LLC", "51107"],
  ["Nova 1 Owner, LLC", "51107"],
  ["Nova Mango Farms LLC", "51153"],
  ["NTT Global Data Centers VA10, LLC", "51153"],
  ["NTT Global Data Centers VA12, LLC", "51153"],
  ["QualityTech, LP", "51107"],
  ["QualityTech, LP", "51153"],
  ["RagingWire Enterprise Solutions, Inc.", "51107"],
  ["Salesforce.com", "51107"],
  ["SI NVA04, LLC", "51153"],
  ["Vadata, Inc.", "51153"],
  ["Vadata, Inc.", "51107"],
  ["Vantage Data Centers VA2, LLC", "51107"],
  ["Vantage Data Centers, LLC", "51107"],
  ["Visa U.S.A. Inc.", null],
  ["Wheeler Survey Company LLC", "51107"],
  ["Yondr JK 2 LLC", "51107"],
];

// The operators the atlas names in the two counties, December 6, 2026.
const OPERATORS: Record<string, string[]> = {
  "51107": [
    "Amazon Web Services", "Digital Realty", "Equinix", "NTT", "CloudHQ",
    "Vantage Data Centers", "Centersquare", "CyrusOne", "Quality Technology Services",
    "Microsoft", "True North Data Solutions", "Aligned", "Google", "Stack Infrastructure",
    "DataBank", "Sabey Data Centers", "Cologix", "BlackChamber Group",
    "Sentinel Data Centers", "EdgeCore", "PowerHouse Data Centers", "Compass Datacenters",
    "GI Partners", "H5 Data Centers", "Lumen Technologies", "PowerHouse", "Visa", "Yondr",
  ],
  "51153": [
    "Amazon Web Services", "Iron Mountain", "Quality Technology Services", "Google",
    "CloudHQ", "Digital Realty", "STACK Infrastructure", "Microsoft",
    "Stack Infrastructure", "NTT",
  ],
};

test("the ties made from the released agreements are these and no others", () => {
  const rows = RELEASED.map(([company, county], i) =>
    agreement(i + 1, company, { county_fips: county }),
  );
  const made: string[] = [];
  for (const [fips, operators] of Object.entries(OPERATORS))
    for (const operator of operators)
      for (const t of agreementsFor(operator, fips, rows, ties as Ties))
        made.push(`${fips} ${operator} <- ${t.agreement.company} (${t.basis})`);
  assert.deepEqual(made.sort(), [
    "51107 Aligned <- Aligned Energy Data Centers (Ashburn), LLC (name)",
    "51107 Amazon Web Services <- Vadata, Inc. (filing)",
    "51107 Cologix <- Cologix US, Inc. (name)",
    "51107 Compass Datacenters <- Compass Datacenters IAD I, LLC (name)",
    "51107 CyrusOne <- CyrusOne LLC (name)",
    "51107 Digital Realty <- Digital Realty Trust, L.P. (name)",
    "51107 Digital Realty <- DuPont Fabros Technology, L.P., also known as DuPont Fabros Technology of Virginia, LP (file_name)",
    "51107 EdgeCore <- EdgeCore Internet Real Estate 1, LLC (name)",
    "51107 Equinix <- Equinix Operating Co., Inc. (name)",
    "51107 H5 Data Centers <- Ashburn Data Property Owner, L.P. (file_name)",
    "51107 Microsoft <- Microsoft Corporation (name)",
    "51107 NTT <- RagingWire Enterprise Solutions, Inc. (file_name)",
    "51107 Quality Technology Services <- QualityTech, LP (filing)",
    "51107 Sabey Data Centers <- Intergate.Ashburn I LLC (file_name)",
    "51107 Stack Infrastructure <- Infomart Ashburn, LLC (file_name)",
    "51107 Vantage Data Centers <- Vantage Data Centers VA2, LLC (name)",
    "51107 Vantage Data Centers <- Vantage Data Centers, LLC (name)",
    "51107 Visa <- Visa U.S.A. Inc. (name)",
    "51107 Yondr <- Yondr JK 2 LLC (name)",
    "51153 Amazon Web Services <- Vadata, Inc. (filing)",
    "51153 Digital Realty <- Digital Realty Trust, LP (name)",
    "51153 Iron Mountain <- Iron Mountain Information Management, LLC (name)",
    "51153 Microsoft <- Microsoft Corporation (name)",
    "51153 NTT <- NTT Global Data Centers VA10, LLC (name)",
    "51153 NTT <- NTT Global Data Centers VA12, LLC (name)",
    "51153 Quality Technology Services <- QualityTech, LP (filing)",
    "51153 STACK Infrastructure <- SI NVA04, LLC (file_name)",
    "51153 Stack Infrastructure <- SI NVA04, LLC (file_name)",
  ]);
});

function study(): StudyMoney {
  return {
    study_url: "https://www.purchasingpolicy.org/data-centers",
    money: "Corporate and PAC direct giving reported in state filing systems.",
    caution: "The tracker does not assert that any donation caused any outcome.",
    state: {
      code: "VA",
      name: "Virginia",
      page: "https://www.purchasingpolicy.org/data-centers/va",
      amount: 36_353_335,
      contributions: 1668,
      recipients: 231,
      first_date: "2023-01-06",
      last_date: "2026-10-13",
      top_payers: [
        { name: "Dominion Energy", amount: 33_720_558 },
        { name: "Amazon", amount: 1_238_887 },
        { name: "Google", amount: 610_000 },
      ],
    },
    recipients: [
      {
        name: "An Official",
        office: "Member of the Virginia General Assembly",
        amount: 1_774_409,
        url: "https://www.purchasingpolicy.org/entity/1",
        payers: [
          { name: "Dominion Energy", amount: 1_720_409 },
          { name: "Amazon", amount: 24_000 },
        ],
        votes: [
          { title: "SB1 (Virginia)", position: "yea", date: "2026-04-22", status: "enacted" },
          { title: "HB2 (Virginia)", position: "nay", date: "2026-03-01", status: "failed" },
          { title: "HB3 (Virginia)", position: "not_voting", date: "2026-03-02", status: null },
        ],
      },
      {
        name: "Another Official",
        office: null,
        amount: 500_000,
        url: "https://www.purchasingpolicy.org/entity/2",
        payers: [{ name: "Dominion Energy", amount: 500_000 }],
      },
    ],
    measures: [],
  };
}

test("an operator's money is its family's, through a tie on the list", () => {
  const found = moneyForOperator("Amazon Web Services", study(), ties as Ties);
  assert.ok(found);
  assert.equal(found.family, "Amazon");
  assert.equal(found.amount, 1_238_887);
  assert.match(found.reason ?? "", /State Corporation Commission/);
  assert.deepEqual(found.recipients.map((r) => [r.name, r.amount, r.votes.length]), [
    ["An Official", 24_000, 3],
  ]);
});

test("an operator with the family's own name needs no tie", () => {
  const found = moneyForOperator("Google", study(), NO_TIES);
  assert.ok(found);
  assert.equal(found.family, "Google");
  assert.equal(found.reason, null);
  assert.deepEqual(found.recipients, []);
});

test("an operator the study does not count, or no study, gives nothing", () => {
  assert.equal(moneyForOperator("Equinix", study(), ties as Ties), null);
  assert.equal(moneyForOperator("Amazon Web Services", study(), NO_TIES), null);
  assert.equal(moneyForOperator("Google", null, NO_TIES), null);
  assert.equal(moneyForOperator(null, study(), NO_TIES), null);
});

test("votes are counted and named in plain words", () => {
  const votes = study().recipients[0].votes!;
  assert.equal(
    voteCount(votes),
    "Voted yes on 1 and no on 1 of 3 recorded votes on the measures the study follows.",
  );
  assert.equal(voteCount([]), "");
  assert.equal(voteCount([votes[0], votes[0]]), "Voted yes on 2 of 2 recorded votes on the measures the study follows.");
  assert.equal(voteCount([votes[2]]), "Did not vote yes or no on the 1 recorded vote on the measures the study follows.");
  assert.equal(voteWord("yea"), "Yes");
  assert.equal(voteWord("nay"), "No");
  assert.equal(voteWord("not_voting"), "Did not vote");
});

test("the title and the map's card say what the atlas says and no more", () => {
  assert.equal(titleOf({ name: "DC21", operator: "Equinix" }), "DC21");
  assert.equal(titleOf({ name: null, operator: "Equinix" }), "Equinix data center");
  assert.equal(titleOf({ name: null, operator: null }), "Data center the map does not name");
  assert.deepEqual(
    hoverLines(
      { name: "DC21", operator: "Equinix", county: "Loudoun County", kind: "building", sqft: 249_000 },
      { on: [alert(1, MIDDLE)], near: [] },
    ),
    {
      title: "DC21",
      lines: [
        "Operator on the map: Equinix.",
        "Building outline of about 249,000 square feet. Loudoun County.",
        "1 reviewed alert is placed on this site.",
      ],
    },
  );
  assert.deepEqual(
    hoverLines({ name: null, operator: null, county: null, kind: "point", sqft: null }, null).lines,
    ["The map names no operator.", "Mapped as a single point, with no outline."],
  );
});

test("a campus the atlas lists under two counties is one data center in both", () => {
  // Found on the hosted data on December 6, 2026: one campus on the Bexar and Medina county
  // line, listed once for each county with the same outline and no point of its own.
  const campus = {
    id: "tx-cccccccccc",
    state: "TX",
    kind: "campus" as const,
    name: "Research Park Campus",
    operator: "Microsoft",
    sqft: 7_241_285,
    coordinates: square(-98.81, 29.41),
  };
  const set = {
    places: [],
    outlines: [
      outline({ ...campus, county: "Medina County" }),
      outline({ ...campus, county: "Bexar County" }),
    ],
  } as unknown as BuiltSet;
  const dc = dataCenter(set, "tx-cccccccccc");
  assert.deepEqual(dc?.counties, ["Medina County", "Bexar County"]);
  assert.equal(dc?.county, "Medina County");
  assert.equal(dc?.sqft, 7_241_285);
  assert.equal(countiesLine(dc!.counties), "Medina County and Bexar County");
  assert.equal(
    hoverLines(dc!, null).lines[1],
    "Campus outline of about 7,241,000 square feet of land. Medina County and Bexar County.",
  );
});

test("a data center in one county says that county", () => {
  const set = { places: [place({})], outlines: [outline({})] } as unknown as BuiltSet;
  assert.deepEqual(dataCenter(set, "va-aaaaaaaaaa")?.counties, ["Loudoun County"]);
  assert.equal(countiesLine([]), "");
  assert.equal(countiesLine(["A County", "B County", "C County"]), "A County, B County and C County");
});
