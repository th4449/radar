// Every released state tax agreement that names one county, with its file. Public since
// December 6, 2026 on the owner's word. An agreement is a reference record: it makes no
// signal and counts toward nothing. Where a state has no release, the section is not shown.
import { useEffect, useState } from "preact/hooks";
import { FileLink } from "./FileLink";
import {
  datedLine,
  promised,
  spanLine,
  type Agreement,
} from "../lib/agreements";
import { loadAgreements } from "../lib/agreementset";
import { loadBuilt } from "../lib/builtset";
import type { BuiltSet } from "../lib/context";
import { agreementsFor, type Ties } from "../lib/datacenter";
import { nameKey } from "../lib/thread";
import { configured } from "../lib/supabase";
import ties from "../lib/ties.json" with { type: "json" };

const TIES = ties as Ties;

/** The operators the map names in a county, each once however it is spelled. */
function operatorsIn(set: BuiltSet | null, state: string, county: string): string[] {
  const seen = new Map<string, string>();
  for (const p of set?.places ?? [])
    if (p.state === state && p.county === county && p.operator)
      if (!seen.has(nameKey(p.operator))) seen.set(nameKey(p.operator), p.operator);
  return [...seen.values()];
}

export default function CountyAgreements({
  state,
  county,
  name,
}: {
  state: string;
  /** The county's code. */
  county: string;
  /** "Loudoun", without the word County. */
  name: string;
}) {
  const [rows, setRows] = useState<Agreement[] | null>(null);
  const [set, setSet] = useState<BuiltSet | null>(null);
  useEffect(() => {
    if (!configured) return;
    loadAgreements(state).then(setRows);
    loadBuilt().then(setSet);
  }, [state]);

  const here = (rows ?? [])
    .filter((a) => a.county_fips === county)
    .sort(
      (a, b) =>
        a.dated.localeCompare(b.dated) || a.company.localeCompare(b.company),
    );
  if (!here.length) return null;
  const operators = operatorsIn(set, state, `${name} County`);
  const tiedTo = (a: Agreement) =>
    operators.filter(
      (operator) => agreementsFor(operator, county, [a], TIES).length > 0,
    );

  return (
    <section class="breaks" id="agreements">
      <h2>State tax agreements that name {name} County</h2>
      <p class="lede">{spanLine(here)}</p>
      <p class="note">
        A state agency released these agreements under a records request. A
        company signs one with the state before it claims the sales tax
        exemption on data center equipment. Each row is one released file. The
        investment and the jobs are floors the company agreed to. They are not
        results, and an agreement does not give the tax that went unpaid. An
        agreement names a county and never a parcel. These rows are not
        signals and they count toward no site.
      </p>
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
          {here.map((a) => {
            const tied = set ? tiedTo(a) : [];
            return (
              <tr>
                <td>
                  {a.company}
                  {a.note && <p class="row-note">{a.note}</p>}
                  {set && (
                    <p class="row-note">
                      {tied.length
                        ? `Tied to the map's operator ${tied.join(" and ")}.`
                        : "Tied to no data center on the map."}
                    </p>
                  )}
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
            );
          })}
        </tbody>
      </table>
      <p class="note">
        A tie to an operator is made by the company's name, by a filing or by
        the name the agency gave the released file. Each data center's own
        page, reached from the map, gives the reason.
      </p>
    </section>
  );
}
