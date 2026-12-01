import { useEffect, useState } from "preact/hooks";
import { configured, supabase } from "./supabase";

/** One context set from public.context_set(). undefined while loading, null if absent. */
export function useContextSet<T>(name: string): T | null | undefined {
  const [set, setSet] = useState<T | null | undefined>(undefined);
  useEffect(() => {
    if (!configured) return;
    supabase
      .rpc("context_set", { want: name })
      .then(({ data, error }) => setSet(error ? null : ((data as T) ?? null)));
  }, [name]);
  return set;
}
