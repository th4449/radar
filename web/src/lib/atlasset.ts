// One state's part of a set the radar keeps from the IM3 atlas's map tiles, fetched once a page
// and shared by the map and the lines under an alert's map.
import { supabase } from "./supabase";

const asked = new Map<string, Promise<unknown>>();

/** The state's part of the set, or null where it is not stored or cannot be read. */
export function loadPart<T>(
  want: "transmission_lines" | "water_service_areas",
  state: string,
): Promise<T | null> {
  const key = `${want}/${state}`;
  let made = asked.get(key);
  if (!made) {
    made = Promise.resolve(
      supabase.rpc("context_part", { want, part: state }),
    ).then(
      ({ data, error }) => (error || !data ? null : data),
      () => null,
    );
    asked.set(key, made);
  }
  return made as Promise<T | null>;
}
