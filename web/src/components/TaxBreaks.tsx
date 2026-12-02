import { useEffect, useState } from "preact/hooks";
import { safeUrl } from "../lib/alerts";
import {
  bigDollars,
  isPowerPlant,
  pricedCount,
  signedTotal,
  sortTaxBreaks,
  stageLine,
  taxBreaksIn,
  type TaxBreak,
  type TaxBreakSet,
} from "../lib/context";
import { localDay } from "../lib/format";
import { configured, supabase } from "../lib/supabase";

const PROGRAM =
  "https://comptroller.texas.gov/economy/development/prop-tax/jeti/applications.php";

function where(a: TaxBreak): string {
  const place = a.county ? `${a.district}, ${a.county} County` : a.district;
  return `${a.number}, ${place}`;
}

/** "2 signed agreements in Texas propose $2 billion in investment". When some give no amount
 * yet, the total says how many it covers. December 2, 2026: an agreement "to be decided" added
 * nothing and the sentence did not say so. */
function signedSentence(signed: number, priced: number, scope: string, total: string): string {
  const agreements = `${signed} signed ${signed === 1 ? "agreement" : "agreements"} ${scope}`;
  if (priced === signed) {
    return `${agreements} ${signed === 1 ? "proposes" : "propose"} ${total} in investment`;
  }
  if (priced === 0) return `${agreements}, none giving an amount yet`;
  return `${agreements}. The ${priced} that give an amount propose ${total} in investment`;
}

function terms(a: TaxBreak): string {
  if (!a.agreement) return "";
  // The Comptroller writes N/A where no job count applies, as for a power plant. Say a power plant
  // only when the project is one.
  const jobs =
    a.agreement.jobs === "N/A"
      ? isPowerPlant(a)
        ? "No jobs required for a power plant"
        : "No job count listed"
      : `${a.agreement.jobs} jobs required`;
  return `${a.agreement.project_type}. Taxable value limited by ${a.agreement.limitation}. ${jobs}.`;
}

function Item({ a }: { a: TaxBreak }) {
  const page = safeUrl(a.page);
  const plant = isPowerPlant(a);
  const name = a.agreement?.applicant ?? a.applicant;
  return (
    <li class={plant ? "plant" : undefined}>
      <div class="break-head">
        <span>
          {plant && <b class="dot running" title="Power plant" />}
          {page ? (
            <a href={page} rel="noopener noreferrer">
              {name}
            </a>
          ) : (
            name
          )}
        </span>
        <span class="num">
          {a.agreement ? a.agreement.investment : "Not signed"}
        </span>
      </div>
      <p class="note">
        {where(a)}. {stageLine(a)}. {terms(a)}
      </p>
    </li>
  );
}

/** Texas JETI applications, statewide or in one county, from the Comptroller's pages. */
export default function TaxBreaks({
  county,
  title,
}: {
  county?: string;
  title: string;
}) {
  const [set, setSet] = useState<TaxBreakSet | null | undefined>(undefined);

  useEffect(() => {
    if (!configured) return;
    supabase
      .rpc("context_set", { want: "tax_breaks" })
      .then(({ data, error }) =>
        setSet(error ? null : ((data as TaxBreakSet) ?? null)),
      );
  }, []);

  if (!configured || set === undefined) return null;
  if (set === null) {
    return county ? null : (
      <>
        <h2>{title}</h2>
        <p class="note">
          The Comptroller's JETI pages are not on the radar yet.
        </p>
      </>
    );
  }
  const apps = sortTaxBreaks(taxBreaksIn(set.applications, county));
  if (county && apps.length === 0) return null;
  const signed = apps.filter((a) => a.agreement);
  const waiting = apps.length - signed.length;
  const dataCenters = apps.filter((a) =>
    /data cent/i.test(`${a.applicant} ${a.agreement?.project_type ?? ""}`),
  ).length;
  const read = set.sources
    .map((s) => s.retrieved_at)
    .sort()
    .at(-1);
  const scope = county ? "in this county" : "in Texas";
  return (
    <section class="breaks">
      <h2>{title}</h2>
      <p class="lede">
        {signed.length > 0
          ? signedSentence(signed.length, pricedCount(signed), scope, bigDollars(signedTotal(signed)))
          : `No signed agreement ${scope} yet`}
        {waiting > 0
          ? `, and ${waiting} more ${waiting === 1 ? "application waits" : "applications wait"}.`
          : "."}{" "}
        {dataCenters === 0
          ? "None names a data center."
          : `${dataCenters} ${dataCenters === 1 ? "names" : "name"} a data center.`}
      </p>
      <p class="note">
        JETI lets a school district limit a project's taxable value for ten
        years in return for jobs and investment. We list every application as
        background: what the state gives up, and where new power plants are
        applying. A teal dot marks a power plant. The county shown is the
        school district's home county, and a district can cross county lines.
      </p>
      <ol class="break-list">
        {apps.map((a) => (
          <Item a={a} />
        ))}
      </ol>
      <p class="note">
        From the Comptroller's{" "}
        <a href={PROGRAM} rel="noopener noreferrer">
          JETI pages
        </a>
        {read ? `, read ${localDay(read)}` : ""}. Each name leads to its
        application and documents.
      </p>
    </section>
  );
}
