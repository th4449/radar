// What the Sources page says about how a source is read. Pure, so the tests run it as it is.

interface Read {
  cadence: string;
  by_hand: boolean;
  released?: boolean;
  use: string;
}

const EVERY: Record<string, string> = {
  daily: "every day",
  weekly: "every week",
  monthly: "every month",
  yearly: "every year",
  once: "once",
  on_demand: "when needed",
};

/** "Every week, by a program. It makes signals that count toward a county." */
export function cadenceLine(s: Read): string {
  const when = EVERY[s.cadence] ?? s.cadence;
  const who = s.released
    ? "by a person, from files the agency released under a records request. No program asks any site for them"
    : s.by_hand
      ? "by a person, who saves the page in a browser. No program asks the site for it"
      : "by a program";
  const use = s.released
    ? "Its records and the released files are listed on the county's page and on the page of each data center they are tied to. They add nothing to a county's count."
    : s.use === "signal"
      ? "Its records are signals and count toward a county."
      : s.use === "baseline"
        ? "It is a list of names, used to recognize a company in other records. It adds nothing to a county's count."
        : "It is shown as context. It adds nothing to a county's count.";
  return `${when.charAt(0).toUpperCase()}${when.slice(1)}, ${who}. ${use}`;
}

/** Why a listed source is not read, in a sentence. */
export function notReadLine(status: string): string {
  if (status === "restricted") return "Its terms bar a program.";
  if (status === "blocked") return "Its site refuses the reader.";
  if (status === "allowed")
    return "A program may read it. It is not read yet.";
  return "Its terms are not checked yet.";
}

/** "Texas", "Michigan" or "United States" for a source's state code. */
export function placeOf(
  code: string,
  states: { code: string; name: string }[],
): string {
  return (
    states.find((s) => s.code === code)?.name ??
    (code === "US" ? "United States" : code === "VA" ? "Virginia" : code)
  );
}
