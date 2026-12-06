// What the IM3 atlas's other layers show at an alert's marker: the nearest transmission line and
// the public water service area the marker lies in. Shown under a public alert's map. It is
// context from other people's maps and never a radar record. Where neither list can be read it
// says nothing.
import { useEffect, useState } from "preact/hooks";
import {
  AROUND_SOURCE,
  areasAt,
  areasText,
  nearLineText,
  nearestLine,
  type AreaSet,
  type LineSet,
} from "../lib/atlasgrid";
import { loadPart } from "../lib/atlasset";

export function AtlasAround({
  state,
  lon,
  lat,
}: {
  state: string;
  lon: number;
  lat: number;
}) {
  const [text, setText] = useState("");
  useEffect(() => {
    let live = true;
    Promise.all([
      loadPart<LineSet>("transmission_lines", state),
      loadPart<AreaSet>("water_service_areas", state),
    ]).then(([lines, areas]) => {
      if (!live) return;
      const said = [
        lines && nearLineText(nearestLine(lines, state, lon, lat)),
        areas &&
          areasText(areasAt(areas, state, lon, lat), areas.mapped_year),
      ].filter(Boolean);
      setText(said.join(" "));
    });
    return () => {
      live = false;
    };
  }, [state, lon, lat]);
  if (!text) return null;
  return (
    <p class="note built-check">
      {text} {AROUND_SOURCE}
    </p>
  );
}
