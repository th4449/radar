// The administrator's list of accepted sites with no public alert: which sites it holds, in
// what order, and the text each alert's boxes start with.
//
// Nothing here publishes. The page publishes one alert at a time, when an administrator
// presses its button, and the database decides whether that site may be published.

import { draftAlert, type DraftSignal } from "./guidance.ts";
import { readyToPublish, type QueueReview } from "./queue.ts";

export interface PublishSignal extends DraftSignal {
  id: number;
  summary: string;
}

export interface PublishAlert {
  id: number;
  headline: string;
  body: string;
  published_at: string | null;
}

export interface PublishRow {
  id: number;
  state: string;
  county_fips: string;
  label: string;
  status: string;
  first_signal_at: string | null;
  signals: PublishSignal[];
  reviews: QueueReview[];
  // A site has at most one alert. The database answers with that row, a list of one or nothing.
  alerts: PublishAlert | PublishAlert[] | null;
}

/** The site's alert, a draft or a public one, if it has any. */
export function alertOf(row: PublishRow): PublishAlert | null {
  if (Array.isArray(row.alerts)) return row.alerts[0] ?? null;
  return row.alerts ?? null;
}

function waits(row: PublishRow, required: number, held: string[]): boolean {
  return (
    row.status === "in_review" &&
    !held.includes(row.state) &&
    readyToPublish(row.reviews, required) &&
    !alertOf(row)?.published_at
  );
}

/**
 * The sites an administrator may publish now: waiting for review, with the acceptances they
 * need, no standing rejection and no public alert. By state, then the newest first record.
 */
export function waitingToPublish(
  rows: PublishRow[],
  required: number,
  held: string[],
): PublishRow[] {
  return rows
    .filter((row) => waits(row, required, held))
    .sort(
      (a, b) =>
        a.state.localeCompare(b.state) ||
        (b.first_signal_at ?? "").localeCompare(a.first_signal_at ?? "") ||
        a.id - b.id,
    );
}

/** How many sites waiting for review the list leaves out: not accepted yet, or rejected. */
export function notListed(rows: PublishRow[], required: number, held: string[]): number {
  return rows.filter((row) => row.status === "in_review" && !waits(row, required, held)).length;
}

/**
 * What the headline and the body start with: the saved draft if there is one, else a draft
 * made from the records, oldest record first. `from` says which, so the page can say so.
 */
export function startingText(row: PublishRow): {
  headline: string;
  body: string;
  from: "saved" | "records";
} {
  const saved = alertOf(row);
  if (saved && (saved.headline.trim() || saved.body.trim())) {
    return { headline: saved.headline, body: saved.body, from: "saved" };
  }
  const ordered = [...row.signals].sort(
    (a, b) => a.event_date.localeCompare(b.event_date) || a.id - b.id,
  );
  return { ...draftAlert(ordered), from: "records" };
}

export function countLine(count: number): string {
  if (count === 0) return "No accepted site waits for an alert.";
  return count === 1
    ? "1 accepted site waits for an alert."
    : `${count} accepted sites wait for an alert.`;
}
