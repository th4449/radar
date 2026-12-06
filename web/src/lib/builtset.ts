// The data centers that already stand, fetched once a page and shared by the map and the check.
import type { BuiltSet } from "./context.ts";
import { supabase } from "./supabase";

let asked: Promise<BuiltSet | null> | null = null;

/** The set, or null where it is not stored or cannot be read. */
export function loadBuilt(): Promise<BuiltSet | null> {
  asked ??= Promise.resolve(
    supabase.rpc("context_set", { want: "existing_data_centers" }),
  ).then(
    ({ data, error }) => (error || !data ? null : (data as BuiltSet)),
    () => null,
  );
  return asked;
}
