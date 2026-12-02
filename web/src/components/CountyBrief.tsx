import { useEffect, useState } from "preact/hooks";
import { fetchAlerts, recordCount, safeUrl, type PublicAlert } from "../lib/alerts";
import { localDay, problem } from "../lib/format";
import {
  loopMonths,
  monthName,
  type CountyCount,
  type MonthCount,
} from "../lib/heat";
import { meetingLine, whoMeets, type Meeting } from "../lib/meetings";
import { href } from "../lib/paths";
import { stageLine } from "../lib/stages";
import { configured, supabase } from "../lib/supabase";

interface Brief {
  records: number;
  months: MonthCount[];
  alerts: PublicAlert[];
  meetings: Meeting[];
}

/** The figures, the year by month, the alerts and the meetings for one county. */
export default function CountyBrief({
  state,
  county,
  name,
}: {
  state: string;
  county: string;
  name: string;
}) {
  const [brief, setBrief] = useState<Brief | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!configured) return;
    const rpc = async <T,>(fn: string): Promise<T[]> => {
      const { data, error: failed } = await supabase.rpc(fn);
      if (failed) throw failed;
      return (data ?? []) as T[];
    };
    Promise.all([
      rpc<CountyCount>("county_record_counts"),
      rpc<MonthCount>("county_record_counts_by_month").catch(() => []),
      fetchAlerts({ state, county }),
      rpc<Meeting>("upcoming_meetings").catch(() => []),
    ])
      .then(([counts, months, alerts, meetings]) =>
        setBrief({
          records: counts.find((c) => c.county_fips === county)?.records ?? 0,
          months: months.filter((m) => m.county_fips === county),
          alerts,
          meetings: meetings.filter((m) => m.county_fips === county),
        }),
      )
      .catch((failed) => setError(problem(failed)));
  }, [state, county]);

  if (!configured) return null;
  if (error) return <p class="warn">The brief did not load. {error}</p>;
  if (!brief) return <p class="note">Loading.</p>;

  const months = loopMonths(new Date());
  const byMonth = new Map(brief.months.map((m) => [m.month, m.records]));
  const most = Math.max(1, ...months.map((m) => byMonth.get(m) ?? 0));
  const today = new Date().toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
  });

  return (
    <>
      <p class="note">As of {today}. Figures come from the radar's database.</p>
      <dl class="figures brief-figures">
        <div>
          <dd>{brief.records.toLocaleString("en-US")}</dd>
          <dt>public records gathered in the past year</dt>
        </div>
        <div>
          <dd>{brief.alerts.length}</dd>
          <dt>
            {brief.alerts.length === 1 ? "reviewed alert" : "reviewed alerts"}
          </dt>
        </div>
        <div>
          <dd>{brief.meetings.length}</dd>
          <dt>
            {brief.meetings.length === 1
              ? "upcoming meeting on the radar"
              : "upcoming meetings on the radar"}
          </dt>
        </div>
      </dl>

      <h2>The past year, month by month</h2>
      <figure class="months" aria-label={`Records in ${name} by month`}>
        <ol>
          {months.map((m) => {
            const n = byMonth.get(m) ?? 0;
            return (
              <li title={`${monthName(m)}: ${n}`}>
                <span class="n">{n || ""}</span>
                <i style={{ height: `${(n / most) * 100}%` }} />
                <span class="m">{monthName(m).slice(0, 3)}</span>
              </li>
            );
          })}
        </ol>
        <figcaption>
          Records the radar gathered in {name}, by the month of each record's
          date.
        </figcaption>
      </figure>

      <h2>Reviewed alerts</h2>
      {brief.alerts.length === 0 ? (
        <p>
          None yet. That does not mean nothing is planned, only that no group of
          records here has passed review.
        </p>
      ) : (
        <ol class="records">
          {brief.alerts.map((a) => (
            <li>
              <h3>
                <a href={href(`/alert/?id=${a.alert_id}`)}>{a.headline}</a>
              </h3>
              <p>
                Published {localDay(a.published_at)}.{" "}
                {recordCount(a.sources.length)}.{" "}
                {stageLine(a.sources.map((r) => r.signal_type))}
              </p>
            </li>
          ))}
        </ol>
      )}

      <h2>Upcoming meetings</h2>
      {brief.meetings.length === 0 ? (
        <p>
          No upcoming meeting here on the agendas the radar reads uses the words
          "data center" right now.
        </p>
      ) : (
        <ol class="records">
          {brief.meetings.map((m) => (
            <li>
              <h3>
                {whoMeets(m.reference)},{" "}
                {new Date(`${m.meeting_date}T12:00:00Z`).toLocaleDateString(
                  "en-US",
                  { month: "long", day: "numeric", timeZone: "UTC" },
                )}
              </h3>
              <p>
                {meetingLine(m)}{" "}
                {safeUrl(m.page) && <span class="mono">{safeUrl(m.page)}</span>}
              </p>
            </li>
          ))}
        </ol>
      )}
    </>
  );
}

export function PrintButton() {
  return (
    <button type="button" class="quiet" onClick={() => window.print()}>
      Print or save as PDF
    </button>
  );
}
