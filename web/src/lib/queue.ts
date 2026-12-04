// What the review queue says about each site's decisions, and the order it shows them in.
// The stored decision values are "confirm", "reject" and "unsure". A page shows words.

export interface QueueReview {
  reviewer_id: string;
  decision: string;
  reversed_at: string | null;
}

const DECISION_NAMES: Record<string, string> = {
  confirm: "Accepted",
  reject: "Rejected",
  unsure: "Unsure",
};

/** "Accepted", "Rejected", "Unsure" or "None yet". Never the stored value. */
export function decisionName(decision: string | undefined | null): string {
  return decision ? (DECISION_NAMES[decision] ?? "Unsure") : "None yet";
}

function standing(reviews: QueueReview[]): QueueReview[] {
  return reviews.filter((r) => !r.reversed_at);
}

/** Enough standing acceptances and no standing rejection. An administrator may publish. */
export function readyToPublish(
  reviews: QueueReview[],
  required: number,
): boolean {
  const live = standing(reviews);
  return (
    live.filter((r) => r.decision === "confirm").length >= required &&
    !live.some((r) => r.decision === "reject")
  );
}

/** "Accepted by 1 of the 2 needed. Rejected by 1." */
export function progressLine(reviews: QueueReview[], required: number): string {
  const live = standing(reviews);
  if (live.length === 0) {
    return `No decision yet. ${required} ${required === 1 ? "acceptance" : "acceptances"} needed.`;
  }
  const count = (d: string) => live.filter((r) => r.decision === d).length;
  const parts = [`Accepted by ${count("confirm")} of the ${required} needed.`];
  if (count("reject")) parts.push(`Rejected by ${count("reject")}.`);
  if (count("unsure")) parts.push(`Unsure: ${count("unsure")}.`);
  if (readyToPublish(reviews, required)) parts.push("Ready to publish.");
  return parts.join(" ");
}

/** The reviewer's own standing decision on a site, if any. */
export function myDecision(
  reviews: QueueReview[],
  userId: string | null,
): QueueReview | undefined {
  return standing(reviews).find((r) => r.reviewer_id === userId);
}

/** A site in review that this reviewer has not decided. */
export function needsMe(
  row: { status: string; reviews: QueueReview[] },
  userId: string | null,
): boolean {
  return row.status === "in_review" && !myDecision(row.reviews, userId);
}

/** Sites waiting for this reviewer first, then the most records, then the newest first record. */
export function orderForMe<
  T extends {
    status: string;
    first_signal_at: string | null;
    signals: unknown[];
    reviews: QueueReview[];
  },
>(rows: T[], userId: string | null): T[] {
  return [...rows].sort(
    (a, b) =>
      Number(needsMe(b, userId)) - Number(needsMe(a, userId)) ||
      b.signals.length - a.signals.length ||
      (b.first_signal_at ?? "").localeCompare(a.first_signal_at ?? ""),
  );
}

export const QUEUE_TABS = [
  {
    status: "in_review",
    label: "Waiting for review",
    help: "Every site the radar finds comes here for a person to check. Open one, check each record against its source and decide. A site stays here until its alert is published.",
  },
  {
    status: "candidate",
    label: "Candidates",
    help: "A new site passes through here. The next processing run sends it to the sites waiting for review. A reviewer may open one before then.",
  },
  {
    status: "confirmed",
    label: "Published",
    help: "Reviewers accepted these and each has a published alert. Taking an alert down returns its site to review.",
  },
  {
    status: "rejected",
    label: "Rejected",
    help: "Reviewers rejected these. They stay here so a later record can be weighed against them.",
  },
] as const;
