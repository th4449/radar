// The key beside a site's score. It explains the columns of the score table to a reviewer.
//
// Every number comes from config/scoring.yaml, by way of places.json. Nothing is written here
// by hand, so the key cannot drift from the scoring. It imports nothing, so the tests run it
// as it is.

export interface ScoringInfo {
  placeholder: boolean;
  points: Record<string, number>;
  half_life_days: Record<string, number>;
  confidence: Record<string, number>;
  bonus: { min_signal_types: number; window_days: number; points: number };
  review_threshold: number;
}

export interface KeyRow {
  term: string;
  meaning: string;
}

type Namer = (kind: string) => string;

function article(noun: string): string {
  return `${/^[aeiou]/i.test(noun) ? "an" : "a"} ${noun}`;
}

function kindPhrase(kind: string, name: Namer): string {
  return article(name(kind).toLowerCase());
}

function list(parts: string[]): string {
  if (parts.length <= 1) return parts.join("");
  return `${parts.slice(0, -1).join(", ")} and ${parts[parts.length - 1]}`;
}

/** "30 for an air permit application and a docket. 15 for a well report." */
function byValue(values: Record<string, number>, name: Namer, unit = ""): string {
  const groups = new Map<number, string[]>();
  for (const [kind, value] of Object.entries(values)) {
    groups.set(value, [...(groups.get(value) ?? []), kindPhrase(kind, name)]);
  }
  return [...groups.entries()]
    .sort((a, b) => b[0] - a[0])
    .map(([value, kinds]) => `${value}${unit} for ${list(kinds)}`)
    .join(". ");
}

const RULE_PHRASES: [string, string][] = [
  ["direct_term", 'when the record uses the words "data center"'],
  ["listed_company", "when the company is on the Comptroller's registered data center list under exactly that name"],
  ["listed_company_loose", "when the company's name is close to one on that list"],
  ["project_code_name", "for a project code name"],
  ["code_word", "for a code word"],
];

export function scoreKey(scoring: ScoringInfo, name: Namer): KeyRow[] {
  const rules = RULE_PHRASES.filter(([rule]) => rule in scoring.confidence).map(
    ([rule, phrase]) => `${scoring.confidence[rule]} ${phrase}`,
  );
  const halfLives = [...new Set(Object.values(scoring.half_life_days))];
  const halves =
    halfLives.length === 1
      ? `It halves every ${halfLives[0]} days.`
      : `It halves every ${byValue(scoring.half_life_days, name, " days")}.`;
  const { bonus } = scoring;
  return [
    {
      term: "Points",
      meaning: `What this kind of record is worth before anything is taken off. ${byValue(scoring.points, name)}.`,
    },
    {
      term: "Confidence",
      meaning: `How sure the rule that made the signal is, from 0 to 1. ${rules.join(". ")}. A signal made by several rules takes the highest.`,
    },
    {
      term: "Decay",
      meaning: `What the record's age leaves of it, from 1 down toward 0. A record dated today is 1. ${halves}`,
    },
    {
      term: "Counts for",
      meaning: "Points times confidence times decay. This is what that kind of record adds to the score.",
    },
    {
      term: "Bonus",
      meaning: `${bonus.points} points when ${bonus.min_signal_types} or more different kinds of record are on the site, dated within ${bonus.window_days} days of each other.`,
    },
    {
      term: "Score",
      meaning: `The Counts for column added up, plus the bonus. Each kind of record counts once, by its strongest signal, so twenty well reports count as one. A site at ${scoring.review_threshold} or more goes to the review queue.`,
    },
  ];
}

export interface WorkedRow {
  signal_type: string;
  points: number;
  confidence: number;
  decay: number;
  value: number;
}

/** One row of the table, worked through with its own numbers. */
export function workedRow(row: WorkedRow | undefined, name: Namer): string {
  if (!row) return "";
  return `The ${name(row.signal_type).toLowerCase()} row: ${row.points} times ${row.confidence} times ${row.decay} comes to ${row.value}.`;
}
