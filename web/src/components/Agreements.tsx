// State tax agreements an agency released under a records request, every row with its notes,
// for reviewers. The agreements and their files are public since December 6, 2026: a county's
// page lists them and a data center's page lists those tied to its operator. This page reads
// the table itself, which only an approved reviewer may.
import { useEffect, useState } from "preact/hooks";
import { FileLink } from "./FileLink";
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
            the organization under a records request. The files are public. A
            county's page lists its agreements, and a data center's page lists
            those tied to its operator.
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
