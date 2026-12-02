import { useEffect, useState } from "preact/hooks";
import { fetchAlerts, safeUrl, type PublicAlert } from "../lib/alerts";
import {
  dayName,
  lobbyLine,
  type LobbySet,
  type NewCompanySet,
  type TaxBreakSet,
  type WaterSet,
} from "../lib/context";
import type { Meeting } from "../lib/meetings";
import { dollars, type StudyMoney } from "../lib/money";
import { configured, supabase } from "../lib/supabase";
import {
  lobbyFor,
  moneyFor,
  partiesOf,
  processCount,
  threadSteps,
  type Step,
} from "../lib/thread";

interface Loaded {
  alerts: PublicAlert[];
  meetings: Meeting[];
  tax: TaxBreakSet | null;
  companies: NewCompanySet | null;
  water: WaterSet | null;
  lobby: LobbySet | null;
  study: StudyMoney | null;
}

async function set<T>(want: string): Promise<T | null> {
  const { data, error } = await supabase.rpc("context_set", { want });
  return error ? null : ((data as T) ?? null);
}

function Record({ s }: { s: Step }) {
  const link = s.url && safeUrl(s.url);
  return (
    <li>
      <div class="break-head">
        <span>
          {s.process}
          {s.who ? `: ${s.who}` : ""}
        </span>
        <span class="num">{dayName(s.date)}</span>
      </div>
      <p class="note">
        {s.what}{" "}
        {link ? (
          <a href={link} rel="noopener noreferrer">
            Read the record
          </a>
        ) : null}
        {link ? ". " : ""}
        {s.source}.
      </p>
    </li>
  );
}

/** One county's public records end to end: what was filed, by whom, and the money on record. */
export default function Thread({
  state,
  county,
  name,
}: {
  state: string;
  county: string;
  name: string;
}) {
  const [data, setData] = useState<Loaded | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (!configured) return;
    // Each call has its own plain return type. Left to infer seven database builders at once,
    // the type checker does not finish.
    const meetings = async (): Promise<Meeting[]> => {
      const { data: rows, error } = await supabase.rpc("upcoming_meetings");
      return error ? [] : ((rows ?? []) as Meeting[]);
    };
    const study = async (): Promise<StudyMoney | null> => {
      const { data: rows, error } = await supabase.rpc("study_money", {
        want: state,
      });
      if (error) return null;
      const first = ((rows ?? []) as { payload: StudyMoney }[])[0];
      return first ? first.payload : null;
    };
    // Started together, awaited one by one.
    const alerts = fetchAlerts({ county });
    const upcoming = meetings();
    const tax = set<TaxBreakSet>("tax_breaks");
    const companies = set<NewCompanySet>("new_companies");
    const water = set<WaterSet>("water_releases");
    const lobby = set<LobbySet>("lobby_clients");
    const money = study();
    const all = async (): Promise<Loaded> => ({
      alerts: await alerts,
      meetings: await upcoming,
      tax: await tax,
      companies: await companies,
      water: await water,
      lobby: await lobby,
      study: await money,
    });
    all()
      .then(setData)
      .catch(() => setFailed(true));
  }, [state, county]);

  if (!configured) return null;
  if (failed) return <p class="warn">The records did not load.</p>;
  if (!data) return <p class="note">Gathering the records.</p>;

  const steps = threadSteps(
    {
      alerts: data.alerts,
      meetings: data.meetings,
      taxBreaks: data.tax?.applications ?? [],
      companies: data.companies?.companies ?? [],
      petitions: data.water?.petitions ?? [],
    },
    county,
  );
  const parties = partiesOf(steps);
  const lobby = data.lobby?.clients ?? [];
  const payersOnAlerts = data.alerts.flatMap((a) => a.study_payers);

  if (steps.length === 0)
    return (
      <p>
        The site holds no reviewed alert, meeting, tax application, new company
        or water petition for {name} today. That is not a finding that nothing
        is planned.
      </p>
    );

  return (
    <>
      <p class="lede">
        {steps.length} public {steps.length === 1 ? "record" : "records"} across{" "}
        {processCount(steps)}{" "}
        {processCount(steps) === 1 ? "process" : "processes"}, naming{" "}
        {parties.length}{" "}
        {parties.length === 1
          ? "company or public body"
          : "companies and public bodies"}
        .
      </p>

      <section class="breaks">
        <h2>The records, newest first</h2>
        <p class="note">
          Each line is one public record: the process it belongs to, who it
          names where the record says, and where to read it. The order is by
          date. It shows sequence, not cause.
        </p>
        <ol class="break-list">
          {steps.map((s) => (
            <Record s={s} />
          ))}
        </ol>
      </section>

      <section class="breaks">
        <h2>Who appears, and the money on record</h2>
        <p class="note">
          Political giving is shown only where a record's company has exactly
          the same name as a payer in the QPQ Tracker's study. A project filed
          under a new company's name does not match its parent.{" "}
          {data.study?.caution ??
            "The tracker does not assert that any donation caused any outcome."}
        </p>
        <ol class="break-list">
          {parties.map((p) => {
            const money = moneyFor(p.name, data.study);
            const registered = lobbyFor(p.name, lobby);
            return (
              <li>
                <div class="break-head">
                  <span>{p.name}</span>
                  <span class="num">
                    {p.steps.length}{" "}
                    {p.steps.length === 1 ? "record" : "records"}
                  </span>
                </div>
                <p class="note">
                  {p.steps
                    .map((s) => `${s.process}, ${dayName(s.date)}`)
                    .join(". ")}
                  .
                </p>
                {money ? (
                  <p class="note">
                    The study counts{" "}
                    {money.amount !== null
                      ? `${dollars(money.amount)} from `
                      : "giving from "}
                    {money.payer} in this state's filings.
                    {money.recipients.length > 0 &&
                      " Among the study's largest recipients: "}
                    {money.recipients.slice(0, 5).map((r, i) => (
                      <>
                        {i > 0 && "; "}
                        <a href={r.url} rel="noopener">
                          {r.name}
                        </a>{" "}
                        {dollars(r.amount)}
                      </>
                    ))}
                    {money.recipients.length > 0 && "."}
                  </p>
                ) : (
                  <p class="note">No payer in the study has this name.</p>
                )}
                {registered && (
                  <p class="note">
                    Registered to lobby the Legislature. {lobbyLine(registered)}
                  </p>
                )}
              </li>
            );
          })}
        </ol>
        {payersOnAlerts.length > 0 && (
          <p class="note">
            Reviewed alerts here also name these payers in the study:{" "}
            {payersOnAlerts
              .filter((p, i, a) => a.findIndex((x) => x.url === p.url) === i)
              .map((p, i) => (
                <>
                  {i > 0 && ", "}
                  <a href={p.url} rel="noopener">
                    {p.name}
                  </a>
                </>
              ))}
            .
          </p>
        )}
        {data.study && (
          <p class="note">
            <a href={data.study.state.page} rel="noopener">
              All the money the study counts in {data.study.state.name}
            </a>
            : who paid, who received it and the state's data center measures.
          </p>
        )}
      </section>
    </>
  );
}
