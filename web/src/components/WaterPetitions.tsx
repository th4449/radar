import { safeUrl } from "../lib/alerts";
import { petitionsIn, waterLine, type WaterSet } from "../lib/context";
import { configured } from "../lib/supabase";
import { useContextSet } from "../lib/useContextSet";

/** Companies asking the PUC to take their land out of a water utility's area, in one county. */
export default function WaterPetitions({
  county,
  title,
}: {
  county: string;
  title: string;
}) {
  const set = useContextSet<WaterSet>("water_releases");
  if (!configured || !set) return null;
  const rows = petitionsIn(set, county);
  if (rows.length === 0) return null;
  return (
    <section class="breaks">
      <h2>{title}</h2>
      <p class="note">
        A landowner files once it controls the land and before it builds. Most
        petitioners are homebuilders, and a petition does not say what will be
        built. Only petitioners whose names show a company are listed.
      </p>
      <ol class="break-list">
        {rows.map((p) => {
          const page = safeUrl(p.page);
          return (
            <li>
              <div class="break-head">
                <span>
                  {page ? (
                    <a href={page} rel="noopener noreferrer">
                      {p.petitioner}
                    </a>
                  ) : (
                    p.petitioner
                  )}
                </span>
              </div>
              <p class="note">{waterLine(p)}</p>
            </li>
          );
        })}
      </ol>
      <p class="note">From the Public Utility Commission's Interchange.</p>
    </section>
  );
}
