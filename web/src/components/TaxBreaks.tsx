import { useEffect, useState } from "preact/hooks";
import { safeUrl } from "../lib/alerts";
import {
  bigDollars,
  isPowerPlant,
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

function terms(a: TaxBreak): string {
  if (!a.agreement) return "";
  const jobs =
    a.agreement.jobs === "N/A"
      ? "No job rule, as a power plant"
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
          ? `${signed.length} signed ${signed.length === 1 ? "agreement" : "agreements"} ${scope} ${signed.length === 1 ? "proposes" : "propose"} ${bigDollars(signedTotal(signed))} in investment`
          : `No signed agreement ${scope} yet`}
        {waiting > 0
          ? `, and ${waiting} more ${waiting === 1 ? "application waits" : "applications wait"}.`
          : "."}{" "}
        {dataCenters === 0
          ? "None names a data center."
          : `${dataCenters} ${dataCenters === 1 ? "names" : "name"} a data center.`}
      </p>
      <p class="note">
        JETI limits a project's school district taxable value for ten years in
        return for jobs and investment. The radar lists every application as
        context: what the state gives up, and where new power plants apply. A
        teal dot marks a power plant. The county is the school district's home
        county, and a district can cross county lines.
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
