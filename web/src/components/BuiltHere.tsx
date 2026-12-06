// Data centers that already stand in one state or one county, tallied from the IM3 atlas's list.
// The list is OpenStreetMap's, a map volunteers keep. It is context and never a radar record,
// and the section says so. Where the list is not stored, or holds nothing here, it shows nothing.
import { useEffect, useState } from "preact/hooks";
import {
  builtAsOf,
  builtCount,
  builtTally,
  roughly,
  type BuiltSet,
} from "../lib/context";
import { loadBuilt } from "../lib/builtset";
import { configured } from "../lib/supabase";

/** How many rows of the table show before the rest are folded into one line. */
const ROWS = 12;

export default function BuiltHere({
  state,
  county,
  place,
}: {
  state: string;
  /** The county's name without the word County, for a county's own page. */
  county?: string;
  /** "Loudoun County" or "Virginia", as the page says it. */
  place: string;
}) {
  const [set, setSet] = useState<BuiltSet | null>(null);
  useEffect(() => {
    if (configured) loadBuilt().then(setSet);
  }, []);
  if (!set) return null;
  const tally = builtTally(set, state, county && `${county} County`);
  if (!tally.buildings && !tally.campuses && !tally.points) return null;
  const rows = county ? tally.operators : tally.counties;
  const top = rows.slice(0, ROWS);
  const rest = rows.slice(ROWS);
  const asOf = builtAsOf(set);
  const fmt = (n: number) => n.toLocaleString("en-US");
  return (
    <section class="breaks">
      <h2>Data centers already built in {place}</h2>
      <p class="lede">
        OpenStreetMap shows {builtCount(tally)} in {place}.
        {tally.sqft > 0 &&
          ` The building outlines cover about ${roughly(tally.sqft)} square feet of ground.`}
      </p>
      <p class="note">
        This is the list of the IM3 Open Source Data Center Atlas, which takes
        it from OpenStreetMap, a map volunteers keep. It misses a data center
        nobody has drawn. A campus and the buildings on it are counted apart,
        and ground covered is not floor space.
        {county
          ? " An operator is shown as the map spells it, so one company can hold two rows."
          : " A county is the one the atlas gives, and a Virginia city that is its own county is listed by name."}{" "}
        None of this is a radar record, and a data center that stands says
        nothing about a new one.
      </p>
      <table>
        <thead>
          <tr>
            <th>{county ? "Operator on the map" : "County"}</th>
            <th class="num">Buildings and points</th>
            <th class="num">Ground covered, sq ft</th>
          </tr>
        </thead>
        <tbody>
          {top.map((r) => (
            <tr>
              <td>
                {r.name || (county ? "No operator on the map" : "No county given")}
              </td>
              <td class="num">{fmt(r.places)}</td>
              <td class="num">{r.sqft ? roughly(r.sqft) : ""}</td>
            </tr>
          ))}
          {rest.length > 0 && (
            <tr>
              <td>
                {fmt(rest.length)} more{" "}
                {county ? "operators and unnamed rows" : "counties"}
              </td>
              <td class="num">
                {fmt(rest.reduce((n, r) => n + r.places, 0))}
              </td>
              <td class="num">
                {roughly(rest.reduce((n, r) => n + r.sqft, 0))}
              </td>
            </tr>
          )}
        </tbody>
      </table>
      <p class="note">
        {asOf ? `Atlas file of ${asOf}. ` : ""}
        Source: <a href={set.atlas}>IM3 Open Source Data Center Atlas</a>,
        Pacific Northwest National Laboratory. ©{" "}
        <a href="https://www.openstreetmap.org/copyright">
          OpenStreetMap contributors
        </a>
        , <a href={set.license_url}>Open Database License</a>.{" "}
        <a href="https://doi.org/10.57931/17054299">Get the atlas's data.</a>
      </p>
    </section>
  );
}
