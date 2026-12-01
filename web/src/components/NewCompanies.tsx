import { safeUrl } from "../lib/alerts";
import {
  dayName,
  formedLine,
  tieLine,
  type NewCompanySet,
} from "../lib/context";
import { localDay } from "../lib/format";
import { configured } from "../lib/supabase";
import { useContextSet } from "../lib/useContextSet";

/** New Texas companies with data center names, statewide or in one county. */
export default function NewCompanies({
  county,
  title,
}: {
  county?: string;
  title: string;
}) {
  const set = useContextSet<NewCompanySet>("new_companies");
  if (!configured || !set) return null;
  const rows = county
    ? set.companies.filter((c) => c.county_fips === county)
    : set.companies;
  if (county && rows.length === 0) return null;
  const read = set.sources
    .map((s) => s.retrieved_at)
    .sort()
    .at(-1);
  return (
    <section class="breaks">
      <h2>{title}</h2>
      <p class="lede">
        {county
          ? `${rows.length} ${rows.length === 1 ? "company" : "companies"} with a data center name may belong here.`
          : `${set.total.toLocaleString("en-US")} companies with data center names were formed in Texas since ${dayName(set.since)}. ${rows.length} may belong to a county the radar watches.`}
      </p>
      <p class="note">
        A project is often formed as its own company months before any other
        record. A company is not a site: its name or its mailing address only
        hints at a place, and a mailing address is often a lawyer's.
      </p>
      <ol class="break-list">
        {rows.map((c) => {
          const link = safeUrl(c.url);
          return (
            <li>
              <div class="break-head">
                <span>
                  {link ? (
                    <a href={link} rel="noopener noreferrer">
                      {c.name}
                    </a>
                  ) : (
                    c.name
                  )}
                </span>
              </div>
              <p class="note">
                {formedLine(c)} {tieLine(c)}
              </p>
            </li>
          );
        })}
      </ol>
      <p class="note">
        From the Comptroller's list of active franchise taxpayers on
        data.texas.gov
        {read ? `, read ${localDay(read)}` : ""}. Each name leads to its row.
      </p>
    </section>
  );
}
