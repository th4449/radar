// What the map layers and the tax break tracker say. Written with them.

import assert from "node:assert/strict";
import { test } from "node:test";
import {
  bigDollars,
  droughtCredit,
  droughtLevel,
  droughtLine,
  isPowerPlant,
  plantFeatures,
  plantLine,
  plantTotals,
  signedTotal,
  sortTaxBreaks,
  stageLine,
  stageOf,
  taxBreaksIn,
  type CountyDrought,
  type DroughtSet,
  type PlantSet,
  type TaxBreak,
} from "../src/lib/context.ts";

const county = (over: Partial<CountyDrought>): CountyDrought => ({
  fips: "48439",
  none: 0,
  d0: 0,
  d1: 0,
  d2: 0,
  d3: 0,
  d4: 0,
  worst: null,
  ...over,
});

test("drought levels run from none to D4", () => {
  assert.equal(droughtLevel(null), 0);
  assert.equal(droughtLevel("D0"), 1);
  assert.equal(droughtLevel("D4"), 5);
});

test("a county's drought line names the worst class covering half of it", () => {
  assert.equal(
    droughtLine(county({ d0: 100, d1: 100, d2: 64.2, worst: "D2" })),
    "Severe drought or worse covers 64 percent of the county.",
  );
  assert.equal(
    droughtLine(county({ d0: 99.99, d1: 32, worst: "D0" })),
    "Abnormally dry conditions or worse cover 100 percent of the county.",
  );
  assert.equal(
    droughtLine(county({ d0: 20 })),
    "20 percent of the county is abnormally dry or worse. No class covers half of it.",
  );
  assert.equal(droughtLine(county({ none: 100 })), "No drought this week.");
  assert.equal(droughtLine(undefined), "No drought figure for this county.");
});

test("the drought credit gives the map date and the Drought Monitor's credit", () => {
  const set: DroughtSet = {
    credit: "Data courtesy of NDMC.",
    states: {
      TX: {
        map_date: "2026-11-24",
        valid_start: "2026-11-24",
        valid_end: "2026-11-30",
        counties: [],
      },
    },
    sources: [],
  };
  assert.equal(
    droughtCredit(set, "TX"),
    "Drought Monitor map for November 24, 2026. Data courtesy of NDMC.",
  );
});

const plants: PlantSet = {
  data_month: "October 2026",
  credit:
    "Source: U.S. Energy Information Administration, Form EIA-860M (October 2026).",
  sources: [],
  plants: [
    {
      plant_id: 58151,
      name: "Central Utility Plant - Texas A&M",
      owner: "Texas A&M",
      state: "TX",
      county: "Brazos",
      status: "operating",
      mw: 45.1,
      lat: 30.6178,
      lon: -96.3433,
      technology: "Natural Gas Fired Combined Cycle",
    },
    {
      plant_id: 58151,
      name: "Central Utility Plant - Texas A&M",
      owner: "Texas A&M",
      state: "TX",
      county: "Brazos",
      status: "planned",
      mw: 5,
      lat: 30.6178,
      lon: -96.3433,
      technology: "Natural Gas Fired Combined Cycle",
      year: 2027,
      stage: "not started",
    },
    {
      plant_id: 1693,
      name: "Alcona",
      owner: "Consumers Energy",
      state: "MI",
      county: "Alcona",
      status: "operating",
      mw: 8,
      lat: 44.562,
      lon: -83.8045,
      technology: "Conventional Hydroelectric",
    },
  ],
};

test("a state's plants become points with one id per plant and status", () => {
  const tx = plantFeatures(plants, "TX");
  assert.equal(tx.features.length, 2);
  assert.deepEqual(tx.features[0].geometry.coordinates, [-96.3433, 30.6178]);
  assert.notEqual(tx.features[0].id, tx.features[1].id);
  assert.equal(plantFeatures(plants, "TX", 20).features.length, 1);
});

test("a plant's line says how big, what kind and how far along", () => {
  assert.equal(
    plantLine(plants.plants[0]),
    "45 MW natural gas fired combined cycle, running.",
  );
  assert.equal(
    plantLine(plants.plants[1]),
    "5 MW natural gas fired combined cycle, planned for 2027, not started.",
  );
  assert.equal(
    plantLine({
      status: "planned",
      mw: 1200,
      technology: "Batteries",
      stage: "mixed",
    }),
    "1,200 MW batteries, planned, units at several stages.",
  );
});

test("plant totals count each state on its own", () => {
  assert.deepEqual(plantTotals(plants, "TX"), {
    running: 1,
    runningMw: 45.1,
    planned: 1,
    plannedMw: 5,
  });
});

const app = (over: Partial<TaxBreak>): TaxBreak => ({
  number: "J0050",
  district: "Lamar CISD",
  applicant: "Tesla, Inc.",
  county_fips: "48157",
  county: "Fort Bend",
  page: "https://comptroller.texas.gov/x?id=J0050",
  first_posted: "2026-08-06",
  last_posted: "2026-08-31",
  phases: ["Application Phase"],
  documents: [
    {
      phase: "Application Phase",
      name: "Application",
      posted: "2026-08-06",
      url: "u",
    },
  ],
  agreement: null,
  ...over,
});

const signed = app({
  number: "J0012",
  applicant: "NRG Cedar Bayou 5 LLC",
  district: "Goose Creek",
  county_fips: "48201",
  phases: ["Agreement Phase", "Application Phase", "Reporting Phase"],
  documents: [
    {
      phase: "Application Phase",
      name: "Application",
      posted: "2023-11-01",
      url: "u",
    },
    {
      phase: "Agreement Phase",
      name: "Agreement",
      posted: "2024-10-17",
      url: "u",
    },
  ],
  first_posted: "2023-11-01",
  agreement: {
    applicant: "NRG Cedar Bayou 5 LLC",
    project_type: "Fossil Fuel Electric Power Generation",
    investment: "$825 Million",
    limitation: "50%",
    jobs: "N/A",
    investment_dollars: 825e6,
  },
});

test("signed agreements come first, largest first, then applications, newest first", () => {
  const big = app({
    number: "J0035",
    agreement: {
      ...signed.agreement!,
      investment: "$10 Billion",
      investment_dollars: 10e9,
    },
    phases: ["Agreement Phase"],
  });
  const older = app({ number: "J0024", first_posted: "2026-01-10" });
  const order = sortTaxBreaks([older, signed, app({}), big]).map(
    (a) => a.number,
  );
  assert.deepEqual(order, ["J0035", "J0012", "J0050", "J0024"]);
});

test("a county's list holds only its own applications", () => {
  assert.deepEqual(
    taxBreaksIn([signed, app({})], "48201").map((a) => a.number),
    ["J0012"],
  );
  assert.equal(taxBreaksIn([signed, app({})]).length, 2);
});

test("power plants are marked by project type or name", () => {
  assert.equal(isPowerPlant(signed), true);
  assert.equal(
    isPowerPlant(app({ applicant: "MPH Bastrop Peakers, LLC" })),
    true,
  );
  assert.equal(isPowerPlant(app({})), false);
});

test("where an application stands, in plain words", () => {
  assert.equal(stageOf(signed), "Signed, reporting");
  assert.equal(stageLine(signed), "Signed, reporting, October 2024");
  assert.equal(stageLine(app({})), "Applied, August 2026");
  assert.equal(
    stageOf(
      app({
        documents: [
          {
            phase: "Application Phase",
            name: "Recommendation",
            posted: "2026-08-31",
            url: "u",
          },
        ],
      }),
    ),
    "Recommended",
  );
});

test("signed totals read as billions or millions", () => {
  assert.equal(signedTotal([signed, app({})]), 825e6);
  assert.equal(bigDollars(825e6), "$825 million");
  assert.equal(bigDollars(155.3e9), "$155 billion");
  assert.equal(bigDollars(1.7e9), "$1.7 billion");
  assert.equal(bigDollars(2e9), "$2 billion");
  // December 2, 2026: the unit was chosen before rounding.
  assert.equal(bigDollars(999.6e6), "$1 billion");
  assert.equal(bigDollars(400e3), "$400,000");
  assert.equal(bigDollars(9.97e9), "$10 billion");
});

import {
  formedLine,
  lobbyLine,
  newLobbyClients,
  petitionsIn,
  tieLine,
  type LobbyClient,
  type NewCompany,
  waterLine,
} from "../src/lib/context.ts";

const company = (over: Partial<NewCompany>): NewCompany => ({
  number: "32106596581",
  name: "THREE FORKS DATA CENTER, LLC",
  charter_date: "2026-06-16",
  city: "Weatherford",
  county_fips: "48367",
  county: "Parker",
  how: "mailing",
  place: null,
  url: "u",
  first_seen: "2026-12-07T09:30:00+00:00",
  ...over,
});

test("a new company says why it may belong to the county and how weak that is", () => {
  assert.equal(
    tieLine(company({})),
    "It gives a mailing address in Weatherford, Parker County, which may be a lawyer's.",
  );
  assert.equal(
    tieLine(company({ how: "name", place: "Red Oak", county: "Ellis" })),
    "Its name holds Red Oak, in Ellis County.",
  );
  assert.equal(formedLine(company({})), "Formed June 16, 2026.");
});

const client = (over: Partial<LobbyClient>): LobbyClient => ({
  client: "Prime Data Centers, LLC",
  group: "Data center operator or developer",
  registrations: 2,
  first_start: "2026-11-10",
  latest_start: "2026-11-10",
  new_this_year: true,
  ...over,
});

test("a lobby client's line gives its group, count and latest start, never a lobbyist", () => {
  assert.equal(
    lobbyLine(client({})),
    "Data center operator or developer. 2 registrations, the latest starting November 10, 2026. First time on the list since last year.",
  );
  assert.equal(
    lobbyLine(client({ registrations: 1, new_this_year: false })),
    "Data center operator or developer. 1 registration, starting November 10, 2026.",
  );
  assert.equal(
    newLobbyClients([client({}), client({ new_this_year: false })]),
    1,
  );
});

test("water petitions are listed in each county they name", () => {
  const set = {
    held_back: 0,
    sources: [],
    petitions: [
      {
        docket: "60337",
        petitioner: "ANDIRON TX 3 LLC",
        case_style:
          "PETITION OF ANDIRON TX 3 LLC TO AMEND AQUA TEXAS, INC.'S CERTIFICATE IN WISE COUNTY",
        counties: ["48497"],
        term: "decertif",
        filed: "2026-11-02",
        page: "p",
      },
    ],
  };
  assert.equal(petitionsIn(set, "48497").length, 1);
  assert.equal(petitionsIn(set, "48201").length, 0);
  assert.equal(
    waterLine(set.petitions[0]),
    "Asks to take land out of a water utility's service area. Docket 60337, a filing of November 2, 2026.",
  );
});
