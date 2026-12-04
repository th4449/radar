import { useEffect, useState } from "preact/hooks";
import { Frame } from "./Frame";
import { ReviewMap } from "./HeatMap";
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
      {hasRelease(state.code) && (
        <p>
          <a href={href("/review/agreements/")}>
            {state.name} tax agreements, released under a records request
          </a>
        </p>
      )}
      <Reads state={state} />
    </section>
  );
}

function hasRelease(code: string): boolean {
  return SOURCES.some((s) => s.state === code && s.released);
}

/** The states the radar reads for reviewers only. No public page shows them. */
export default function Pilot() {
  const names = PILOT_STATES.map((s) => s.name).join(" and ");
  if (PILOT_STATES.length === 0) {
    return (
      <Frame need="reviewer">
        {() => (
          <>
            <h1>No state is read for reviewers only</h1>
            <p class="lede">
              Every state the radar reads is on the public pages. Its sites
              are in the <a href={href("/review/queue/")}>review queue</a>.
            </p>
          </>
        )}
      </Frame>
    );
  }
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
