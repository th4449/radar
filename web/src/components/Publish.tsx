// The administrator's list of accepted sites that have no public alert. One page in place of
// opening each site in turn. Each alert is still read and published one at a time: there is no
// control for the whole list. The database decides whether a site may be published.
import { useEffect, useState } from "preact/hooks";
import { Frame } from "./Frame";
import { longDate, problem, signalName } from "../lib/format";
import { PUBLIC_TEXT_WARNING } from "../lib/guidance";
import { href } from "../lib/paths";
import { PILOT_STATES, stateNameAny, whereLineAny } from "../lib/pilot";
import {
  alertOf,
  countLine,
  notListed,
  startingText,
  waitingToPublish,
  type PublishRow,
} from "../lib/publish";
import { supabase } from "../lib/supabase";

const HELD = PILOT_STATES.map((s) => s.code);

function where(row: PublishRow): string {
  return row.county_fips
    ? whereLineAny(row.state, row.county_fips)
    : stateNameAny(row.state);
}

function One({ row, onPublished }: { row: PublishRow; onPublished: () => void }) {
  const start = startingText(row);
  const [headline, setHeadline] = useState(start.headline);
  const [body, setBody] = useState(start.body);
  const [alertId, setAlertId] = useState<number | null>(alertOf(row)?.id ?? null);
  const [saved, setSaved] = useState(start.from === "saved");
  const [published, setPublished] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function save(publish: boolean) {
    setBusy(true);
    setError("");
    const fields: Record<string, unknown> = {
      headline: headline.trim(),
      body: body.trim(),
    };
    if (publish) fields.published_at = new Date().toISOString();
    const query = alertId
      ? supabase.from("alerts").update(fields).eq("id", alertId)
      : supabase.from("alerts").insert({ site_id: row.id, ...fields });
    const { data, error: failed } = await query.select("id").single();
    setBusy(false);
    if (failed) {
      setError(problem(failed));
      return;
    }
    setAlertId(data.id);
    setSaved(true);
    if (publish) {
      setPublished(true);
      onPublished();
    }
  }

  const records = [...row.signals].sort(
    (a, b) => a.event_date.localeCompare(b.event_date) || a.id - b.id,
  );
  const site = href(`/review/site/?id=${row.id}`);

  if (published) {
    return (
      <section class="publish-one">
        <h3>{row.label}</h3>
        <p>
          Published.{" "}
          <a href={href(`/alert/?id=${alertId}`)} target="_blank" rel="noopener">
            See the public alert
          </a>
          . To correct it or take it down, <a href={site}>open the site</a>.
        </p>
      </section>
    );
  }

  const ready = headline.trim() && body.trim();
  return (
    <section class="publish-one">
      <h3>
        <a href={site} target="_blank" rel="noopener">
          {row.label}
        </a>
      </h3>
      <p>{where(row)}</p>
      <ul class="publish-records">
        {records.map((s) => (
          <li>
            {longDate(s.event_date)}, {signalName(s.signal_type).toLowerCase()}: {s.summary}
          </li>
        ))}
      </ul>
      <form class="plain" onSubmit={(e) => e.preventDefault()}>
        <p class="note">
          {saved
            ? "This is the draft saved for this site. It is not public."
            : "This text was made from the records above. Nobody has read it yet."}
        </p>
        <label for={`headline-${row.id}`}>Headline</label>
        <input
          id={`headline-${row.id}`}
          type="text"
          value={headline}
          onInput={(e) => setHeadline((e.target as HTMLInputElement).value)}
        />
        <label for={`body-${row.id}`}>Body</label>
        <textarea
          id={`body-${row.id}`}
          value={body}
          onInput={(e) => setBody((e.target as HTMLTextAreaElement).value)}
        />
        <div class="row">
          <button type="button" disabled={busy || !ready} onClick={() => save(true)}>
            Publish
          </button>
          <button
            type="button"
            class="quiet"
            disabled={busy || !ready}
            onClick={() => save(false)}
          >
            Save the draft
          </button>
          <a href={site} target="_blank" rel="noopener">
            Open the site and its sources
          </a>
        </div>
        {error && <p class="warn">{error}</p>}
      </form>
    </section>
  );
}

function List() {
  const [rows, setRows] = useState<PublishRow[] | null>(null);
  const [required, setRequired] = useState(1);
  const [done, setDone] = useState(0);
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    (async () => {
      const settings = await supabase
        .from("app_settings")
        .select("confirmations_required")
        .single();
      const sites = await supabase
        .from("sites")
        .select(
          "id, state, county_fips, label, status, first_signal_at," +
            " signals(id, signal_type, event_date, summary, extracted)," +
            " reviews(reviewer_id, decision, reversed_at)," +
            " alerts(id, headline, body, published_at)",
        )
        .eq("status", "in_review")
        .limit(500);
      if (!live) return;
      if (sites.error) {
        setError(problem(sites.error));
        return;
      }
      setRequired(settings.data?.confirmations_required ?? 1);
      setRows((sites.data ?? []) as unknown as PublishRow[]);
    })();
    return () => {
      live = false;
    };
  }, []);

  const waiting = rows ? waitingToPublish(rows, required, HELD) : [];
  const left = rows ? notListed(rows, required, HELD) : 0;
  const states = [...new Set(waiting.map((r) => r.state))];

  return (
    <>
      <h1>Accepted sites without an alert</h1>
      <p class="lede">
        Each site here holds the acceptances it needs and is not public. It
        goes on the public site when its alert is published, and on the map
        where its record gives a place. Read the text, correct it and publish,
        one site at a time.
      </p>
      <p class="public-text">
        <strong>{PUBLIC_TEXT_WARNING}</strong>
      </p>
      <p class="note">
        Write in the language of signals. Do not say a data center is planned
        unless a source record says so. Do not name private individuals. An
        alert carries its source links and can be taken down from the site's
        page.
      </p>

      {error && <p class="warn">{error}</p>}
      {rows === null && !error && <p class="note">Loading.</p>}
      {rows !== null && (
        <p>
          <strong>{countLine(waiting.length - done)}</strong>
          {done > 0 && ` Published from this page: ${done}.`}
          {left > 0 &&
            ` ${left} ${left === 1 ? "site" : "sites"} waiting for review ${left === 1 ? "is" : "are"} not listed: ${left === 1 ? "it lacks" : "they lack"} an acceptance or ${left === 1 ? "holds" : "hold"} a rejection.`}{" "}
          <a href={href("/review/queue/")}>Open the queue.</a>
        </p>
      )}

      {states.map((code) => (
        <>
          <h2>{stateNameAny(code)}</h2>
          {waiting
            .filter((r) => r.state === code)
            .map((row) => (
              <One
                key={row.id}
                row={row}
                onPublished={() => setDone((n) => n + 1)}
              />
            ))}
        </>
      ))}
    </>
  );
}

export default function Publish() {
  return <Frame need="admin">{() => <List />}</Frame>;
}
