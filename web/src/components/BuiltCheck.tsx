// One line that holds a record's place against the data centers that already stand. Shown under
// a public alert's map and beside a record on the reviewer's page. It is a check on the place,
// from a volunteer map, and never a radar record. Where the list cannot be read it says nothing.
import { useEffect, useState } from "preact/hooks";
import { BUILT_CHECK_SOURCE, builtNear, builtNearLine } from "../lib/builtcheck";
import { loadBuilt } from "../lib/builtset";

export function BuiltCheck({
  state,
  lon,
  lat,
  lead,
}: {
  state: string;
  lon: number;
  lat: number;
  /** Words that open the line, for a page where the marker is not in view. */
  lead?: string;
}) {
  const [line, setLine] = useState("");
  useEffect(() => {
    let live = true;
    loadBuilt().then((set) => {
      if (live && set) setLine(builtNearLine(builtNear(set, state, lon, lat)));
    });
    return () => {
      live = false;
    };
  }, [state, lon, lat]);
  if (!line) return null;
  return (
    <p class="note built-check">
      {lead}
      {line} {BUILT_CHECK_SOURCE}
    </p>
  );
}
