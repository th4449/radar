import { useEffect, useState } from "preact/hooks";
import { Frame } from "./Frame";
import { ReviewMap } from "./HeatMap";
import {
  AGREEMENT_COLUMNS,
  byCounty,
  datedLine,
  fromRows,
  promised,
  spanLine,
  type Agreement,
} from "../lib/agreements";
import { problem } from "../lib/format";
import { href } from "../lib/paths";
import { PILOT_STATES } from "../lib/pilot";
import { coverageOf, SOURCES, sourceLink, type StateInfo } from "../lib/places";
import { QUEUE_TABS } from "../lib/queue";
import { supabase } from "../lib/supabase";

/** The queue, narrowed to one state and one stage. */
function queueLink(code: string, status: string): string {
  return href(`/review/queue/?show=${status}&state=${code}`);
}

function Stages({ state }: { state: StateInfo }) {
  const [counts, setCounts] = useState<Record<string, number | null>>({});
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    for (const tab of QUEUE_TABS) {
      supabase
        .from("sites")
        .select("id", { count: "exact", head: true })
        .eq("state", state.code)
        .eq("status", tab.status)
        .then(({ count, error: failed }) => {
          if (!live) return;
          if (failed) setError(problem(failed));
          else setCounts((c) => ({ ...c, [tab.status]: count ?? 0 }));
        });
    }
    return () => {
      live = false;
    };
  }, [state.code]);

  return (
    <>
      <h2>{state.name} sites in the queue</h2>
      {error && <p class="warn">{error}</p>}
      <table class="desk">
        <tbody>
          {QUEUE_TABS.map((tab) => (
            <tr>
              <th>{tab.label}</th>
              <td class="num">{counts[tab.status] ?? "…"}</td>
              <td>
                <a href={queueLink(state.code, tab.status)}>Open the list</a>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}

function Reads({ state }: { state: StateInfo }) {
  const sources = SOURCES.filter((s) => s.state === state.code);
  return (
    <>
      <h2>What is read in {state.name}</h2>
      <table class="reads">
        <thead>
          <tr>
            <th>Source</th>
            <th>What one record says</th>
            <th>What it cannot say</th>
          </tr>
        </thead>
        <tbody>
          {sources.map((s) => (
            <tr>
              <td>
                <a href={sourceLink(s.url, href)}>{s.name}</a>
                <br />
                {s.read ? `Read ${s.cadence}.` : "Not read."}
              </td>
              <td>{s.record}</td>
              <td>{s.cannot}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}

/** How long a link to a released file works, in seconds. Long enough to start a large one. */
const FILE_LINK_SECONDS = 300;

/** Opens the released file in a new tab. The archive checks the reader each time. */
function FileLink({ path, company }: { path: string; company: string }) {
  const [error, setError] = useState("");

  async function open(event: Event) {
    event.preventDefault();
    setError("");
    // Opened before the wait, or the browser treats it as a pop-up and stops it.
    const tab = window.open("", "_blank");
    if (tab) tab.opener = null;
    const { data, error: failed } = await supabase.storage
      .from("archive")
      .createSignedUrl(path, FILE_LINK_SECONDS);
    if (failed || !data?.signedUrl) {
      tab?.close();
      setError(failed ? problem(failed) : "The file could not be opened.");
      return;
    }
    if (tab) tab.location.href = data.signedUrl;
    else window.location.assign(data.signedUrl);
  }

  return (
    <>
      <a href="#" onClick={open} aria-label={`Open the file for ${company}`}>
        Open the file
      </a>
      {error && <p class="warn">{error}</p>}
    </>
  );
}

function Agreements({ state }: { state: StateInfo }) {
  const [rows, setRows] = useState<Agreement[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    supabase
      .from("tax_agreements")
      .select(AGREEMENT_COLUMNS)
      .eq("state", state.code)
      .then(({ data, error: failed }) => {
        if (!live) return;
        if (failed) setError(problem(failed));
        else setRows(fromRows(data));
      });
    return () => {
      live = false;
    };
  }, [state.code]);

  // A state with no release loaded has no section.
  if (!error && !rows?.length) return null;
  const groups = byCounty(rows ?? [], state.counties);

  return (
    <>
      <h2>{state.name} tax agreements, released under a records request</h2>
      {error && <p class="warn">{error}</p>}
      <p>
        A state agency released these agreements under a records request. A
        company signs one with the state before it claims the tax exemption.
        Each row is one released file, read by a person. The investment and the
        jobs are floors the company agreed to. They are not results. An
        agreement names a county and never a parcel.
      </p>
      <p>
        These rows are not signals and they count toward no site. Read the
        file before you rely on a row, and report a row that is wrong.
      </p>
      {groups.map((group) => (
        <>
          <h3>{group.title}</h3>
          <p>{spanLine(group.rows)}</p>
          <table class="agreements">
            <thead>
              <tr>
                <th>Company, as the agreement names it</th>
                <th>Dated</th>
                <th>Form</th>
                <th>Agreed floors</th>
                <th>Performance date</th>
                <th>File</th>
              </tr>
            </thead>
            <tbody>
              {group.rows.map((a) => (
                <tr>
                  <td>
                    {a.company}
                    {a.note && <p class="row-note">{a.note}</p>}
                  </td>
                  <td data-label="Dated">{datedLine(a.dated)}</td>
                  <td data-label="Form">{a.kind}</td>
                  <td data-label="Agreed floors">{promised(a)}</td>
                  <td data-label="Performance date">{a.performance_date}</td>
                  <td>
                    {a.storage_path ? (
                      <FileLink path={a.storage_path} company={a.company} />
                    ) : (
                      "Kept for administrators"
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      ))}
    </>
  );
}

function One({ state }: { state: StateInfo }) {
  return (
    <section>
      <p>{coverageOf(state)}</p>
      <ReviewMap
        state={state}
        open={(_fips, name) => ({
          href: queueLink(state.code, "candidate"),
          text: `See the ${name} County sites`,
        })}
      />
      <p class="note">
        A county's shade is a count of records gathered in the past year. It is
        not a forecast.
      </p>
      <Stages state={state} />
      <Agreements state={state} />
      <Reads state={state} />
    </section>
  );
}

/** The states the radar reads for reviewers only. No public page shows them. */
export default function Pilot() {
  const names = PILOT_STATES.map((s) => s.name).join(" and ");
  return (
    <Frame need="reviewer">
      {() => (
        <>
          <h1>{names} pilot</h1>
          <p class="lede">
            These records are read for reviewers only. {names} is not on the
            public maps or in the public counts, and no alert there can be
            published yet.
          </p>
          <p>
            Review these sites as you would any other: open one, read each
            record at its source, then accept, reject or mark it unsure. Your
            decisions are kept. The public Sources page says which sources are
            read. Nothing else here reaches the public until the organization
            opens the state.
          </p>
          {PILOT_STATES.map((state) => (
            <One state={state} />
          ))}
        </>
      )}
    </Frame>
  );
}
