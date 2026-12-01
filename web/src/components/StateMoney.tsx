import { useEffect, useState } from "preact/hooks";
import { safeUrl } from "../lib/alerts";
import { localDay } from "../lib/format";
import {
  dayName,
  dollars,
  moneyLine,
  statusWord,
  type StudyMoney,
} from "../lib/money";
import { configured, supabase } from "../lib/supabase";

interface Row {
  payload: StudyMoney;
  url: string;
  retrieved_at: string;
}

/** What data center payers gave in a state's politics, from the QPQ Tracker's study. */
export default function StateMoney({ state }: { state: string }) {
  const [row, setRow] = useState<Row | null | undefined>(undefined);

  useEffect(() => {
    if (!configured) return;
    supabase
      .rpc("study_money", { want: state })
      .then(({ data, error }) =>
        setRow(error ? null : (((data ?? [])[0] as Row | undefined) ?? null)),
      );
  }, [state]);

  if (!configured || row === undefined) return null;
  if (row === null)
    return (
      <p class="note">
        The QPQ Tracker's figures for this state are not on the radar yet.
      </p>
    );
  const m = row.payload;
  return (
    <section class="money">
      <p class="lede">{moneyLine(m)}</p>
      <p class="note">
        From the{" "}
        <a href={m.study_url} rel="noopener">
          QPQ Tracker's study of who paid for the data centers
        </a>
        , a project of the same organization. {m.money} {m.caution}
      </p>
      <div class="money-grid">
        <div>
          <h3>Largest payers here</h3>
          <ol class="money-list">
            {m.state.top_payers.map((p) => (
              <li>
                <span>{p.name}</span>
                <span class="num">{dollars(p.amount)}</span>
              </li>
            ))}
          </ol>
        </div>
        <div>
          <h3>Largest recipients</h3>
          <ol class="money-list">
            {m.recipients.slice(0, 8).map((r) => (
              <li>
                <span>
                  <a href={r.url} rel="noopener">
                    {r.name}
                  </a>
                  {r.office && <small>{r.office}</small>}
                </span>
                <span class="num">{dollars(r.amount)}</span>
              </li>
            ))}
          </ol>
        </div>
      </div>
      {m.measures.length > 0 && (
        <>
          <h3>Data center measures in {m.state.name}</h3>
          <ol class="records measures">
            {m.measures.map((x) => {
              const link = x.url && safeUrl(x.url);
              return (
                <li>
                  <p>
                    {link ? (
                      <a href={link} rel="noopener noreferrer">
                        {x.title}
                      </a>
                    ) : (
                      x.title
                    )}
                  </p>
                  <p class="note">
                    {[statusWord(x.status), x.date && dayName(x.date)]
                      .filter(Boolean)
                      .join(", ")}
                  </p>
                </li>
              );
            })}
          </ol>
        </>
      )}
      <p class="note">
        <a href={m.state.page} rel="noopener">
          {m.state.name} in the study
        </a>
        . The radar read these figures from the study's feed on{" "}
        {localDay(row.retrieved_at)}.
      </p>
    </section>
  );
}
