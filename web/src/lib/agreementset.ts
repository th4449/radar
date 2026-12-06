// A state's released tax agreements as anyone may read them, fetched once a page.
import { fromList, type Agreement } from "./agreements.ts";
import { supabase } from "./supabase";

const asked = new Map<string, Promise<Agreement[] | null>>();

/** The state's agreements, or null where the list cannot be read. */
export function loadAgreements(state: string): Promise<Agreement[] | null> {
  let found = asked.get(state);
  if (!found) {
    found = Promise.resolve(
      supabase.rpc("tax_agreement_list", { want: state }),
    ).then(
      ({ data, error }) => (error ? null : fromList(data)),
      () => null,
    );
    asked.set(state, found);
  }
  return found;
}
