// One line that holds a record's place against the data centers that already stand. Shown under
// a public alert's map and beside a record on the reviewer's page. It is a check on the place,
// from a volunteer map, and never a radar record. Where the list cannot be read it says nothing.
import { useEffect, useState } from "preact/hooks";
import {
  BUILT_CHECK_SOURCE,
  about,
  builtNear,
  builtNearLine,
} from "../lib/builtcheck";
import { loadBuilt } from "../lib/builtset";
import { sitesAt, titleOf, type SiteAt } from "../lib/datacenter";
import { href } from "../lib/paths";

/** How many data centers the line links before it stops. */
const LINKS = 3;

export function BuiltCheck({
  state,
  lon,
  lat,
  lead,
  links = false,
}: {
  state: string;
  lon: number;
  lat: number;
  /** Words that open the line, for a page where the marker is not in view. */
  lead?: string;
  /** Link the data centers the marker is on or within 500 meters of. A public page does. */
  links?: boolean;
}) {
  const [line, setLine] = useState("");
  const [sites, setSites] = useState<SiteAt[]>([]);
  useEffect(() => {
    let live = true;
    loadBuilt().then((set) => {
      if (!live || !set) return;
      setLine(builtNearLine(builtNear(set, state, lon, lat)));
      setSites(sitesAt(set, state, lon, lat).slice(0, LINKS));
    });
    return () => {
      live = false;
    };
  }, [state, lon, lat]);
  if (!line) return null;
  return (
    <>
      <p class="note built-check">
        {lead}
        {line} {BUILT_CHECK_SOURCE}
      </p>
      {links && sites.length > 0 && (
        <p class="note built-check">
          {sites.map((site, i) => (
            <>
              {i > 0 && " "}
              <a href={href(`/data-center/?id=${site.id}`)}>
                {titleOf(site)}
              </a>
              {site.meters === 0
                ? ", which the marker falls inside."
                : `, ${about(site.meters)} away.`}
            </>
          ))}{" "}
          Each link opens what the radar holds about that data center.
        </p>
      )}
    </>
  );
}
