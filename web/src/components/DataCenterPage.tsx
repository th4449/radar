// One data center that already stands, and what the radar holds about it: the reviewed alerts
// placed on its ground, the state tax agreements tied to the company that runs it, and what
// the QPQ Tracker's study counts from that company's family. Every tie shows the rule that
// made it. See web/src/lib/datacenter.ts.
//
// The data center is OpenStreetMap's by way of the IM3 atlas. It is not a radar record, and
// nothing on this page is a signal or adds to a count.
import { useEffect, useState } from "preact/hooks";
import { FileLink } from "./FileLink";
import HeatMaps from "./HeatMap";
import { datedLine, promised, type Agreement } from "../lib/agreements";
import { loadAgreements } from "../lib/agreementset";
import { fetchAlerts, recordCount, type PublicAlert } from "../lib/alerts";
import { about } from "../lib/builtcheck";
import { loadBuilt } from "../lib/builtset";
import { builtAsOf, builtLine, type BuiltSet } from "../lib/context";
import {
  NEARBY_M,
  agreementsFor,
  countiesLine,
  countyFipsOf,
  dataCenter,
  moneyForOperator,
  namesOperator,
  recordsFor,
  recordsLine,
  tieReason,
  titleOf,
  voteCount,
  voteWord,
  type DataCenter,
  type OperatorMoney,
  type Ties,
} from "../lib/datacenter";
import { localDay } from "../lib/format";
import { dayName, dollars, span, type StudyMoney } from "../lib/money";
import { href } from "../lib/paths";
import { countyPath, stateByCode, stateName } from "../lib/places";
import { configured, supabase } from "../lib/supabase";
import ties from "../lib/ties.json" with { type: "json" };

const TIES = ties as Ties;

/** A data center's id as the radar writes it: "va-3f9c2a71b0". */
function idFrom(search: string): string {
  const value = new URLSearchParams(search).get("id") ?? "";
  return /^[a-z]{2}-[0-9a-f]{10}$/.test(value) ? value : "";
}

/** "a building of about 249,000 square feet", in the atlas's terms. */
function mapped(dc: DataCenter): string {
  const size = dc.sqft
    ? ` of about ${(Math.round(dc.sqft / 1000) * 1000).toLocaleString("en-US")} square feet`
    : "";
  if (dc.kind === "campus") return `a campus${size}${size ? " of land" : ""}`;
  if (dc.kind === "building") return `a building${size}`;
  return "a single point with no outline";
}

function AlertItem({
  alert,
  operator,
  meters,
  from = "the outline",
}: {
  alert: PublicAlert;
  operator: string | null;
  /** Given for an alert that is nearby and not on the site. */
  meters?: number;
  from?: string;
}) {
  const names = namesOperator(alert, operator);
  return (
    <li>
      <h3>
        <a href={href(`/alert/?id=${alert.alert_id}`)}>{alert.headline}</a>
      </h3>
      <p>
        Reviewed alert, published {localDay(alert.published_at)}. It rests on{" "}
        {recordCount(alert.sources.length)}.
        {meters !== undefined &&
          ` Its record's place is ${about(meters)} from ${from}.`}
      </p>
      {operator && (names || meters === undefined) && (
        <p class="note">
          {names
            ? `The alert names ${operator}, the operator the map gives here.`
            : `The alert does not name ${operator}, the operator the map gives here.`}
        </p>
      )}
    </li>
  );
}

function Records({
  dc,
  alerts,
}: {
  dc: DataCenter;
  alerts: PublicAlert[] | null | undefined;
}) {
  if (alerts === undefined) return <p class="note">Loading.</p>;
  if (!alerts)
    return <p class="warn">The radar's alerts did not load.</p>;
  const found = recordsFor(dc, alerts);
  return (
    <>
      <p>
        {recordsLine(found)}{" "}
        {dc.outlines.length
          ? `A reviewed alert is listed as on the site when the place its public record gives falls inside the outline the map draws. One within ${NEARBY_M} meters is listed as nearby and is not assigned to it.`
          : `The map gives this data center a single point and no outline, so no record is placed on it. A reviewed alert within ${NEARBY_M} meters is listed as nearby.`}
      </p>
      {found.on.length > 0 && (
        <>
          <h3 class="sub">On this site</h3>
          <ol class="records">
            {found.on.map((alert) => (
              <AlertItem alert={alert} operator={dc.operator} />
            ))}
          </ol>
        </>
      )}
      {found.near.length > 0 && (
        <>
          <h3 class="sub">Within {NEARBY_M} meters</h3>
          <ol class="records">
            {found.near.map(({ alert, meters }) => (
              <AlertItem
                alert={alert}
                operator={dc.operator}
                meters={meters}
                from={dc.outlines.length ? "the outline" : "the point"}
              />
            ))}
          </ol>
        </>
      )}
    </>
  );
}

function AgreementItem({
  a,
  reason,
  url,
  namesCounty,
}: {
  a: Agreement;
  reason: string;
  url: string | null;
  namesCounty: boolean;
}) {
  return (
    <li>
      <h3>{a.company}</h3>
      <p>
        Dated {datedLine(a.dated)}. Form: {a.kind}. Agreed floors:{" "}
        {promised(a)}. Performance date: {a.performance_date}.
        {!namesCounty && " The agreement names no county."}
        {a.note && ` ${a.note}`}
      </p>
      <p class="note">
        {reason}
        {url && (
          <>
            {" "}
            <a href={url} rel="noopener noreferrer">
              Read the filing.
            </a>
          </>
        )}
      </p>
      <p>
        {a.storage_path ? (
          <FileLink
            path={a.storage_path}
            company={a.company}
            words="Open the released agreement"
          />
        ) : (
          "The released file is kept for administrators."
        )}
      </p>
    </li>
  );
}

function TaxAgreements({
  dc,
  fips,
  agreements,
}: {
  dc: DataCenter;
  fips: string | null;
  agreements: Agreement[] | null;
}) {
  const state = stateName(dc.state);
  const county = fips ? countyPath(fips) : null;
  if (!agreements)
    return <p class="warn">The tax agreements did not load.</p>;
  if (!agreements.length)
    return (
      <p>
        The radar holds no released tax agreements for {state}.
        {county && dc.state === "TX" && (
          <>
            {" "}
            Texas tax breaks under JETI are listed by county:{" "}
            <a href={href(county)}>{dc.county}</a>.
          </>
        )}
      </p>
    );
  const found = agreementsFor(dc.operator, fips, agreements, TIES);
  return (
    <>
      <p>
        A state agency released these agreements under a records request. A
        company signs one with the state before it claims the sales tax
        exemption on data center equipment. An agreement names a company and a
        county and no building, so each one is listed for every data center the
        map gives this operator in the county. The investment and the jobs are
        floors the company agreed to. An agreement does not give the tax that
        went unpaid.
      </p>
      {found.length > 0 ? (
        <ol class="records">
          {found.map((t) => (
            <AgreementItem
              a={t.agreement}
              reason={tieReason(t, dc.operator ?? "")}
              url={t.url}
              namesCounty={t.names_county}
            />
          ))}
        </ol>
      ) : (
        <p>
          {!dc.operator
            ? "The map names no operator here, so no agreement is tied to this data center."
            : !fips
              ? dc.county
                ? `No released agreement names ${dc.county}.`
                : "The map gives this data center no county, so no agreement is tied to it."
              : `No released agreement is tied to ${dc.operator} in ${dc.county}. An agreement signed by a company with another name is tied only where a filing or the state's own file name says whose it is.`}
        </p>
      )}
      {county && (
        <p>
          <a href={href(`${county}#agreements`)}>
            Every released agreement that names {dc.county}
          </a>
        </p>
      )}
    </>
  );
}

function Money({
  dc,
  study,
}: {
  dc: DataCenter;
  study: StudyMoney | null | undefined;
}) {
  const state = stateName(dc.state);
  if (study === undefined) return <p class="note">Loading.</p>;
  if (study === null)
    return (
      <p>The QPQ Tracker's figures for {state} are not on the radar yet.</p>
    );
  const source = (
    <p class="note">
      From the{" "}
      <a href={study.state.page} rel="noopener">
        QPQ Tracker's study of who paid for the data centers
      </a>
      , a project of the same organization. {study.money} {study.caution}
    </p>
  );
  const found: OperatorMoney | null = moneyForOperator(
    dc.operator,
    study,
    TIES,
  );
  if (!found)
    return (
      <>
        <p>
          {dc.operator
            ? `The study counts no giving from a payer named ${dc.operator} in ${state} filings.`
            : "The map names no operator here, so no payer in the study is tied to this data center."}{" "}
          It counts {dollars(study.state.amount)} from utilities, pipeline
          companies, data center operators, cloud companies and developers in{" "}
          {state}.
        </p>
        {source}
      </>
    );
  const when = span(study.state.first_date, study.state.last_date);
  return (
    <>
      <p>
        {found.amount !== null
          ? `The study counts ${dollars(found.amount)} from ${found.family} in ${state} filings${when ? `, ${when}` : ""}.`
          : `The study counts giving from ${found.family} in ${state} filings.`}
        {found.reason && (
          <>
            {" "}
            The map's operator here is {dc.operator}. {found.reason}
            {found.url && (
              <>
                {" "}
                <a href={found.url} rel="noopener noreferrer">
                  Read the filing.
                </a>
              </>
            )}
          </>
        )}
      </p>
      {found.recipients.length > 0 ? (
        <>
          <h3 class="sub">
            The study's largest recipients that {found.family} gave to
          </h3>
          <ol class="money-list wide">
            {found.recipients.map((r) => (
              <li>
                <span>
                  <a href={r.url} rel="noopener">
                    {r.name}
                  </a>
                  {r.office && <small>{r.office}</small>}
                  {r.votes.length > 0 && (
                    <details class="votes">
                      <summary>{voteCount(r.votes)}</summary>
                      <ul>
                        {r.votes.map((v) => (
                          <li>
                            <b>{voteWord(v.position)}.</b> {v.title}
                            {v.date && ` Voted ${dayName(v.date)}.`}
                          </li>
                        ))}
                      </ul>
                    </details>
                  )}
                </span>
                <span class="num">{dollars(r.amount)}</span>
              </li>
            ))}
          </ol>
        </>
      ) : (
        <p>
          None of the study's largest recipients in {state} is listed with a
          gift from {found.family}.
        </p>
      )}
      <p>
        These are state officials and their votes on state measures. The radar
        holds no county board vote on this data center.
      </p>
      {source}
    </>
  );
}

export default function DataCenterPage() {
  const id = idFrom(window.location.search);
  const [set, setSet] = useState<BuiltSet | null | undefined>(undefined);
  const [alerts, setAlerts] = useState<PublicAlert[] | null | undefined>(
    undefined,
  );
  const [agreements, setAgreements] = useState<Agreement[] | null | undefined>(
    undefined,
  );
  const [study, setStudy] = useState<StudyMoney | null | undefined>(undefined);

  useEffect(() => {
    if (configured && id) loadBuilt().then(setSet);
  }, [id]);
  const dc = set && id ? dataCenter(set, id) : null;
  const state = dc?.state;

  useEffect(() => {
    if (!state) return;
    document.title = `${titleOf(dc!)} · Data Center Early Warning Radar`;
    fetchAlerts({ state }).then(setAlerts, () => setAlerts(null));
    loadAgreements(state).then(setAgreements);
    Promise.resolve(supabase.rpc("study_money", { want: state })).then(
      ({ data, error }) =>
        setStudy(
          error
            ? null
            : (((data ?? []) as { payload: StudyMoney }[])[0]?.payload ?? null),
        ),
      () => setStudy(null),
    );
  }, [state, id]);

  if (!configured)
    return (
      <p class="warn">
        This copy of the site was built without a database address.
      </p>
    );
  if (id && set === undefined) return <p class="note">Loading.</p>;
  if (!dc || !set)
    return (
      <>
        <h1>No such data center</h1>
        <p>
          The radar has no data center at this address. Its list comes from
          OpenStreetMap, and an address changes when a mapper moves or redraws
          a building. <a href={href("/")}>Find it on the map.</a>
        </p>
      </>
    );

  const info = stateByCode(dc.state);
  // A campus on a county line is listed under each county. The links go to the first of
  // them the radar has a page for.
  const home =
    dc.counties.find((c) => countyFipsOf(c, info?.counties ?? [])) ?? dc.county;
  const fips = countyFipsOf(home, info?.counties ?? []);
  const county = fips ? countyPath(fips) : null;
  const place = [countiesLine(dc.counties), info?.name ?? dc.state]
    .filter(Boolean)
    .join(", ");
  const asOf = builtAsOf(set);
  return (
    <article class="prose">
      <p class="kicker">
        Data center already built
        {info && (
          <>
            {" in "}
            <a href={href(`/${info.slug}/`)}>{info.name}</a>
          </>
        )}
      </p>
      <h1>{titleOf(dc)}</h1>
      <p class="lede">
        OpenStreetMap maps this as {mapped(dc)} in {place}.{" "}
        {dc.operator
          ? `It names ${dc.operator} as the operator.`
          : "It names no operator."}
      </p>
      <p>
        This page gathers what the radar holds about it: reviewed alerts placed
        on its ground, state tax agreements tied to the company that runs it
        and the political giving the QPQ Tracker's study counts from that
        company. Each tie shows the rule that made it. No record here says who
        developed or built it.
      </p>

      <h2>Reviewed alerts on this ground</h2>
      <Records dc={dc} alerts={alerts} />

      <h2>Tax agreements</h2>
      {agreements === undefined ? (
        <p class="note">Loading.</p>
      ) : (
        <TaxAgreements
          dc={{ ...dc, county: home }}
          fips={fips}
          agreements={agreements}
        />
      )}

      <h2>Political money</h2>
      <Money dc={dc} study={study} />

      <h2>Where</h2>
      <p>
        The ring marks this data center. {builtLine(dc)} White markers are
        reviewed alerts.
      </p>
      <HeatMaps
        state={dc.state}
        county={fips ?? undefined}
        spot={[dc.lon, dc.lat]}
        paper
      />
      <p>
        {county && <a href={href(county)}>Everything in {home}</a>}
        {county && info && ". "}
        {info && (
          <a href={href(`/${info.slug}/`)}>Everything in {info.name}</a>
        )}
        .
      </p>

      <h2>Where this comes from</h2>
      <p>
        The data center, its name, its operator and its outline are from
        OpenStreetMap, a map volunteers keep, by way of the IM3 Open Source
        Data Center Atlas. {asOf ? `Atlas file of ${asOf}. ` : ""}A volunteer
        map can be wrong or out of date, and it misses a data center nobody has
        drawn. It is not a radar record. ©{" "}
        <a href="https://www.openstreetmap.org/copyright">
          OpenStreetMap contributors
        </a>
        , <a href={set.license_url}>Open Database License</a>.{" "}
        <a href={set.atlas}>See the atlas.</a>
      </p>
      <p>
        <a href={href("/methodology/#data-centers")}>
          How the radar ties records to a data center
        </a>
        . <a href={href("/corrections/")}>Send a correction</a>.
      </p>
    </article>
  );
}
