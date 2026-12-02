// One county's records laid end to end, and the money shown only on a whole-name match.

import assert from "node:assert/strict";
import { test } from "node:test";
import {
  lobbyFor,
  moneyFor,
  nameKey,
  partiesOf,
  processCount,
  threadSteps,
  type ThreadInput,
} from "../src/lib/thread.ts";

const input: ThreadInput = {
  alerts: [
    {
      alert_id: 1,
      site_id: 1,
      headline: "Records name one site near Granbury",
      body: "",
      published_at: "2026-11-20T00:00:00Z",
      confirmed_by_count: 1,
      status: "published",
      state: "TX",
      county_fips: "48221",
      label: "Granbury",
      geometry: null,
      study_payers: [],
      sources: [
        {
          url: "https://example.gov/permit",
          source: "TCEQ pending air permit lists",
          retrieved_at: "2026-11-01T00:00:00Z",
          sha256: "a".repeat(64),
          signal_type: "air_permit",
          event_date: "2026-03-27",
          reference: "TCEQ permit 123",
        },
      ],
    },
  ],
  meetings: [
    {
      meeting_date: "2026-12-10",
      county_fips: "48221",
      state: "TX",
      reference: "City of Granbury, meeting of December 10, 2026",
      page: "https://example.gov/agenda",
      terms: ["data center"],
      rule_making: false,
    },
  ],
  taxBreaks: [],
  companies: [
    {
      number: "1",
      name: "ONCOR ELECTRIC DELIVERY COMPANY LLC",
      charter_date: "2026-06-16",
      city: "Granbury",
      county_fips: "48221",
      county: "Hood",
      how: "mailing",
      place: null,
      url: "https://data.texas.gov/x",
      first_seen: "2026-12-01T00:00:00Z",
    },
  ],
  petitions: [
    {
      docket: "60337",
      petitioner: "ANDIRON TX 3 LLC",
      case_style: "x",
      counties: ["48497"],
      term: "decertif",
      filed: "2026-11-02",
      page: "https://example.gov/docket",
    },
  ],
};

test("a county's thread holds only its own records, newest first, each with its process", () => {
  const steps = threadSteps(input, "48221");
  assert.deepEqual(
    steps.map((s) => [s.date, s.process]),
    [
      ["2026-12-10", "Public meeting"],
      ["2026-06-16", "Company formed"],
      ["2026-03-27", "Air permit application"],
    ],
  );
  assert.equal(steps[0].who, "City of Granbury");
  assert.equal(
    steps[2].what,
    "Records name one site near Granbury (TCEQ permit 123)",
  );
  assert.equal(processCount(steps), 3);
  assert.equal(threadSteps(input, "48497")[0].who, "ANDIRON TX 3 LLC");
});

test("a thread never says a data center is coming", () => {
  for (const s of threadSteps(input, "48221"))
    assert.doesNotMatch(
      `${s.process} ${s.what}`,
      /is coming|will be built|is planned/i,
    );
});

test("names compare whole, without legal form or punctuation", () => {
  assert.equal(
    nameKey("Oncor Electric Delivery Company LLC"),
    "ONCOR ELECTRIC DELIVERY",
  );
  assert.equal(nameKey("NRG Energy, Inc."), "NRG ENERGY");
  assert.notEqual(nameKey("NRG Cedar Bayou 5 LLC"), nameKey("NRG Energy"));
});

test("parties are the named companies and bodies, each with its records", () => {
  const parties = partiesOf(threadSteps(input, "48221"));
  assert.deepEqual(
    parties.map((p) => [p.name, p.steps.length]),
    [
      ["City of Granbury", 1],
      ["ONCOR ELECTRIC DELIVERY COMPANY LLC", 1],
    ],
  );
});

const study = {
  study_url: "https://www.purchasingpolicy.org/data-centers",
  money: "",
  caution: "The tracker does not assert that any donation caused any outcome.",
  state: {
    code: "TX",
    name: "Texas",
    page: "",
    amount: 6178562,
    contributions: 1313,
    recipients: 12,
    first_date: null,
    last_date: null,
    top_payers: [{ name: "Oncor Electric Delivery", amount: 1300000 }],
  },
  recipients: [
    {
      name: "An Officeholder",
      office: "State Senator",
      amount: 90000,
      url: "https://www.purchasingpolicy.org/entity/00000000-0000-0000-0000-000000000000",
      payers: [
        { name: "Oncor Electric Delivery", amount: 40000 },
        { name: "NRG Energy", amount: 5000 },
      ],
    },
  ],
  measures: [],
};

test("money shows only where a record's company has the same name as a payer", () => {
  const found = moneyFor("ONCOR ELECTRIC DELIVERY COMPANY LLC", study);
  assert.equal(found?.payer, "Oncor Electric Delivery");
  assert.equal(found?.amount, 1300000);
  assert.deepEqual(
    found?.recipients.map((r) => [r.name, r.amount]),
    [["An Officeholder", 40000]],
  );
  // A project company does not match its parent.
  assert.equal(moneyFor("NRG Cedar Bayou 5 LLC", study), null);
  assert.equal(moneyFor("Oncor Electric Delivery", null), null);
});

test("a payer outside the top list still shows what it gave the largest recipients", () => {
  const found = moneyFor("NRG Energy, Inc.", study);
  assert.equal(found?.payer, "NRG Energy");
  assert.equal(found?.amount, null);
  assert.equal(found?.recipients[0].amount, 5000);
});

test("lobby registrations match on the whole name too", () => {
  const clients = [
    {
      client: "Oncor Electric Delivery Company LLC",
      group: "Power supplier aimed at large loads",
      registrations: 3,
      first_start: "2026-01-01",
      latest_start: "2026-02-01",
      new_this_year: false,
    },
  ];
  assert.equal(
    lobbyFor("ONCOR ELECTRIC DELIVERY COMPANY LLC", clients)?.registrations,
    3,
  );
  assert.equal(lobbyFor("Oncor Holdings", clients), null);
});
