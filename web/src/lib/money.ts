// The QPQ Tracker's money figures for a state, as public.study_money() gives them.

export interface StudyMoney {
  study_url: string;
  money: string;
  caution: string;
  state: {
    code: string;
    name: string;
    page: string;
    amount: number;
    contributions: number;
    recipients: number;
    first_date: string | null;
    last_date: string | null;
    top_payers: { name: string; amount: number }[];
  };
  recipients: {
    name: string;
    office: string | null;
    amount: number;
    url: string;
    payers: { name: string; amount: number }[];
    /** How the recipient voted on the study's measures. Missing in a copy read before votes
     * were kept. */
    votes?: StudyVote[];
  }[];
  measures: {
    title: string;
    type: string | null;
    status: string | null;
    date: string | null;
    url: string | null;
  }[];
}

/** One recorded vote of a recipient on a measure the study follows. */
export interface StudyVote {
  title: string;
  position: "yea" | "nay" | "not_voting" | "abstain" | "absent" | "present";
  date: string | null;
  status: string | null;
}

/** "$6.2M", "$520K", "$950". */
export function dollars(n: number): string {
  if (n >= 1_000_000) return `$${(n / 1_000_000).toFixed(1)}M`;
  if (n >= 10_000) return `$${Math.round(n / 1000)}K`;
  if (n >= 1000) return `$${(n / 1000).toFixed(1)}K`;
  return `$${Math.round(n)}`;
}

/** "January 2023 to September 2026". */
export function span(first: string | null, last: string | null): string {
  const month = (d: string) =>
    new Date(`${d.slice(0, 10)}T12:00:00Z`).toLocaleDateString("en-US", {
      month: "long",
      year: "numeric",
      timeZone: "UTC",
    });
  if (first && last) return `${month(first)} to ${month(last)}`;
  return "";
}

/** The opening sentence. It says what was given and never what it bought. */
export function moneyLine(m: StudyMoney): string {
  const when = span(m.state.first_date, m.state.last_date);
  return `Utilities, pipeline companies, data center operators, cloud companies and developers in the study gave ${dollars(m.state.amount)} in ${m.state.contributions.toLocaleString("en-US")} contributions reported in ${m.state.name} filings${when ? `, ${when}` : ""}.`;
}

/** "Enacted", "Pending". */
export function statusWord(status: string | null): string {
  if (!status) return "";
  const s = status.replace(/_/g, " ");
  return s.charAt(0).toUpperCase() + s.slice(1);
}

/** "June 20, 2025", read as a calendar day with no time zone. */
export function dayName(d: string): string {
  return new Date(`${d.slice(0, 10)}T12:00:00Z`).toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
    timeZone: "UTC",
  });
}
