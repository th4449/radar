import { useEffect, useState } from "preact/hooks";
import { Frame } from "./Frame";
import { longDate, problem, signalName } from "../lib/format";
import type { Account } from "../lib/session";
import { supabase } from "../lib/supabase";
import type { Review, Site, SiteStatus } from "../lib/types";
import { href } from "../lib/paths";
import { PILOT_STATES, stateNameAny, whereLineAny } from "../lib/pilot";
import { STATES } from "../lib/places";
import {
  decisionName,
  myDecision,
  needsMe,
  orderForMe,
  progressLine,
  QUEUE_TABS,
} from "../lib/queue";

interface Row extends Site {
  signals: { signal_type: string }[];
  reviews: Pick<Review, "reviewer_id" | "decision" | "reversed_at">[];
}

function where(row: Row): string {
  return row.county_fips
    ? whereLineAny(row.state, row.county_fips)
    : stateNameAny(row.state);
}

/** Every state a reviewer may see: the listed ones, then those read for reviewers only. */
const PLACES = [
  ...STATES.map((s) => ({ code: s.code, name: s.name })),
  ...PILOT_STATES.map((s) => ({
    code: s.code,
    name: `${s.name}, reviewers only`,
  })),
];

/** The state named in the address, or "" for every state. */
function firstPlace(): string {
  const asked = new URLSearchParams(window.location.search).get("state");
  return PLACES.find((p) => p.code === asked)?.code ?? "";
}

/** The tab to open with: the one named in the address, else the first. */
function firstTab(): SiteStatus {
  const asked = new URLSearchParams(window.location.search).get("show");
  return (QUEUE_TABS.find((t) => t.status === asked)?.status ??
    "in_review") as SiteStatus;
}

function List({ account }: { account: Account }) {
  const [status, setStatus] = useState<SiteStatus>(firstTab());
  const [place, setPlace] = useState(firstPlace());
  const [rows, setRows] = useState<Row[] | null>(null);
  const [counts, setCounts] = useState<Record<string, number | null>>({});
  const [required, setRequired] = useState(1);
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    supabase
      .from("app_settings")
      .select("confirmations_required")
      .single()
      .then(({ data }) => {
        if (live && data) setRequired(data.confirmations_required ?? 1);
      });
    return () => {
      live = false;
    };
  }, []);

  useEffect(() => {
    let live = true;
    setCounts({});
    for (const tab of QUEUE_TABS) {
      let query = supabase
        .from("sites")
        .select("id", { count: "exact", head: true })
        .eq("status", tab.status);
      if (place) query = query.eq("state", place);
      query.then(({ count }) => {
        if (live) setCounts((c) => ({ ...c, [tab.status]: count ?? null }));
      });
    }
    return () => {
      live = false;
    };
  }, [place]);

  useEffect(() => {
    let live = true;
    setRows(null);
    setError("");
    const url = new URL(window.location.href);
    url.searchParams.set("show", status);
    if (place) url.searchParams.set("state", place);
    else url.searchParams.delete("state");
    window.history.replaceState(null, "", url);
    let query = supabase
      .from("sites")
      .select(
        "id, state, county_fips, label, status, first_signal_at," +
          " signals(signal_type), reviews(reviewer_id, decision, reversed_at)",
      )
      .eq("status", status);
    if (place) query = query.eq("state", place);
    query
      .order("first_signal_at", { ascending: false })
      .limit(200)
      .then(({ data, error: failed }) => {
        if (!live) return;
        if (failed) setError(problem(failed));
        else
          setRows(orderForMe((data ?? []) as unknown as Row[], account.userId));
      });
    return () => {
      live = false;
    };
  }, [status, place]);

  const tab = QUEUE_TABS.find((t) => t.status === status)!;
  const waiting = rows?.filter((r) => needsMe(r, account.userId)).length ?? 0;

  return (
    <>
      <h1>Review queue</h1>
      <p class="lede">
        Each row is a place where public records cluster. The sites with the
        most records come first. A count is not a finding.
      </p>

      <p class="queue-place">
        <label for="place">State</label>
        <select
          id="place"
          value={place}
          onChange={(e) => setPlace((e.target as HTMLSelectElement).value)}
        >
          <option value="">Every state</option>
          {PLACES.map((p) => (
            <option value={p.code}>{p.name}</option>
          ))}
        </select>
      </p>

      <nav class="tabs" aria-label="Sites by stage">
        {QUEUE_TABS.map((t) => (
          <button
            type="button"
            class={t.status === status ? "tab current" : "tab"}
            aria-pressed={t.status === status}
            onClick={() => setStatus(t.status as SiteStatus)}
          >
            {t.label}
            {counts[t.status] != null && (
              <span class="count">{counts[t.status]}</span>
            )}
          </button>
        ))}
      </nav>
      <p class="note">{tab.help}</p>

      {error && <p class="warn">{error}</p>}
      {rows === null && !error && <p class="note">Loading.</p>}
      {rows !== null && rows.length === 0 && (
        <p>
          Nothing here now.
          {status === "in_review" &&
            " Every site the radar finds arrives here at the next processing run."}
        </p>
      )}
      {status === "in_review" && rows !== null && rows.length > 0 && (
        <p>
          <strong>
            {waiting === 0
              ? "You have decided every site waiting for review."
              : `${waiting} ${waiting === 1 ? "site waits" : "sites wait"} for your decision.`}
          </strong>{" "}
          {waiting > 0 &&
            (waiting === 1 ? "It is listed first." : "They are listed first.")}
        </p>
      )}
      {status === "in_review" && account.admin && rows !== null && rows.length > 0 && (
        <p>
          An accepted site is not on the public map until its alert is
          published.{" "}
          <a href={href("/review/publish/")}>Publish accepted sites from one page.</a>
        </p>
      )}
      {rows !== null && rows.length > 0 && (
        <div class="scroll">
          <table class="queue">
            <thead>
              <tr>
                <th>Site</th>
                <th>Where</th>
                <th>Records</th>
                <th>First record</th>
                <th>Decisions</th>
                <th>Yours</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => {
                const kinds = [
                  ...new Set(row.signals.map((s) => signalName(s.signal_type))),
                ];
                const mine = myDecision(row.reviews, account.userId);
                const due = needsMe(row, account.userId);
                return (
                  <tr class={due ? "due" : undefined}>
                    <td>
                      <a href={href(`/review/site/?id=${row.id}`)}>
                        {row.label}
                      </a>
                    </td>
                    <td data-label="Where">{where(row)}</td>
                    <td data-label="Records">
                      {row.signals.length}: {kinds.join(", ").toLowerCase()}
                    </td>
                    <td data-label="First record">
                      {longDate(row.first_signal_at)}
                    </td>
                    <td data-label="Decisions">
                      {progressLine(row.reviews, required)}
                    </td>
                    <td data-label="Yours">
                      {due ? (
                        <a href={href(`/review/site/?id=${row.id}`)}>
                          <strong>Decide</strong>
                        </a>
                      ) : (
                        decisionName(mine?.decision)
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}

export default function Queue() {
  return (
    <Frame need="reviewer">{(account) => <List account={account} />}</Frame>
  );
}
