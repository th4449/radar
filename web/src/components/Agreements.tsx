// State tax agreements an agency released under a records request. Approved reviewers only:
// the database gives the rows and the files to nobody else, whether the state is public or
// held. See db/migrations/20261203000003_tax_agreements.sql.
import { useEffect, useState } from "preact/hooks";
import { Frame } from "./Frame";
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
import { PILOT_STATES } from "../lib/pilot";
import { SOURCES, STATES, type StateInfo } from "../lib/places";
import { supabase } from "../lib/supabase";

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

function StateAgreements({ state }: { state: StateInfo }) {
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

/** Every state, public or held, that has a release on the Sources list. */
const RELEASE_STATES: StateInfo[] = [...STATES, ...PILOT_STATES].filter((state) =>
  SOURCES.some((s) => s.state === state.code && s.released),
);

export default function Agreements() {
  return (
    <Frame need="reviewer">
      {() => (
        <>
          <h1>Tax agreements</h1>
          <p class="lede">
            Agreements between a state and a data center company, released to
            the organization under a records request. Reviewers read them. No
            public page shows them.
          </p>
          {RELEASE_STATES.length === 0 && <p>No release is loaded.</p>}
          {RELEASE_STATES.map((state) => (
            <StateAgreements state={state} />
          ))}
        </>
      )}
    </Frame>
  );
}
