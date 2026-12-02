// Upcoming meetings whose agendas use the words "data center". From
// public.upcoming_meetings(): only what the government's own agenda already says.

export interface Meeting {
  meeting_date: string;
  county_fips: string;
  state: string;
  /** "City of Granbury, meeting of December 3, 2026". */
  reference: string;
  /** The government's page for the meeting. Null when it gives none. */
  page: string | null;
  terms: string[];
  rule_making: boolean;
}

/** The meetings in a state or a county. */
export function meetingsIn(
  all: Meeting[],
  where: { state?: string; county?: string },
): Meeting[] {
  return all.filter(
    (m) =>
      (!where.state || m.state === where.state) &&
      (!where.county || m.county_fips === where.county),
  );
}

/** The government's name without the meeting date the reference ends with. */
export function whoMeets(reference: string): string {
  return reference.replace(/, meeting of .*$/, "");
}

/** What a reader is told about one meeting. Never that a data center is planned. */
export function meetingLine(m: Meeting): string {
  const words = m.terms.map((t) => `"${t}"`);
  const list =
    words.length <= 1
      ? (words[0] ?? '"data center"')
      : `${words.slice(0, -1).join(", ")} and ${words[words.length - 1]}`;
  const rule = m.rule_making
    ? " They appear next to rule-making language, such as a moratorium or a zoning change."
    : "";
  return `The agenda uses the words ${list}.${rule}`;
}

export const MEETINGS_NOTE =
  'Each agenda below uses the phrase "data center." An item can mention data centers and be about something else, so read the agenda before you go. These meetings are open to the public, and most take public comment. The agenda usually says how.';
