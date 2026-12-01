import { useEffect, useState } from "preact/hooks";
import { safeUrl } from "../lib/alerts";
import { problem } from "../lib/format";
import {
  meetingLine,
  meetingsIn,
  MEETINGS_NOTE,
  whoMeets,
  type Meeting,
} from "../lib/meetings";
import { countyName } from "../lib/places";
import { configured, supabase } from "../lib/supabase";

function day(iso: string): { weekday: string; date: string } {
  const d = new Date(`${iso}T12:00:00Z`);
  return {
    weekday: d.toLocaleDateString("en-US", {
      weekday: "long",
      timeZone: "UTC",
    }),
    date: d.toLocaleDateString("en-US", {
      month: "long",
      day: "numeric",
      timeZone: "UTC",
    }),
  };
}

/** Upcoming meetings whose agendas use the words "data center", soonest first. */
export default function Meetings({
  state,
  county,
}: {
  state?: string;
  county?: string;
}) {
  const [meetings, setMeetings] = useState<Meeting[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!configured) return;
    supabase.rpc("upcoming_meetings").then(({ data, error: failed }) => {
      if (failed) setError(problem(failed));
      else
        setMeetings(meetingsIn((data ?? []) as Meeting[], { state, county }));
    });
  }, [state, county]);

  if (!configured) return null;
  if (error) return <p class="warn">The meetings did not load. {error}</p>;
  if (!meetings) return <p class="note">Loading.</p>;
  return (
    <>
      {meetings.length > 0 && <p class="note">{MEETINGS_NOTE}</p>}
      {meetings.length === 0 ? (
        <p>
          No upcoming meeting
          {county ? " in this county" : state ? " in this state" : ""} on the
          agendas the radar reads uses those words right now.
        </p>
      ) : (
        <ol class="meetings">
          {meetings.map((m) => {
            const when = day(m.meeting_date);
            const link = safeUrl(m.page);
            return (
              <li>
                <p class="when">
                  <strong>{when.date}</strong>
                  {when.weekday}
                </p>
                <div>
                  <h3>{whoMeets(m.reference)}</h3>
                  <p>
                    {county ? "" : `${countyName(m.county_fips)}. `}
                    {meetingLine(m)}{" "}
                    {link && (
                      <a href={link} rel="noopener noreferrer">
                        Read the agenda
                      </a>
                    )}
                  </p>
                </div>
              </li>
            );
          })}
        </ol>
      )}
    </>
  );
}
