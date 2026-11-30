// What a reviewer needs beside a record and beside a score: where to look, what to confirm,
// and what the score's columns mean. The words come from lib/guidance and lib/scorekey.

import { signalName } from "../lib/format";
import type { Guide } from "../lib/guidance";
import { SCORING } from "../lib/places";
import { scoreKey, workedRow, type WorkedRow } from "../lib/scorekey";

/** What to confirm for one record, and where to look. */
export function Check({ guide }: { guide: Guide }) {
  return (
    <div class="check">
      {guide.matched && (
        <p>
          <strong>How it was matched.</strong> {guide.matched}
        </p>
      )}
      <p>
        <strong>Where to look.</strong> {guide.where}
      </p>
      {(guide.links.length > 0 || guide.find.length > 0) && (
        <ul>
          {guide.links.map((link) => (
            <li>
              <a href={link.href} target="_blank" rel="noreferrer">
                {link.label}
              </a>
            </li>
          ))}
          {guide.find.map((line) => (
            <li>{line}</li>
          ))}
        </ul>
      )}
      <p>
        <strong>Confirm.</strong>
      </p>
      <ul>
        {guide.confirm.map((line) => (
          <li>{line}</li>
        ))}
      </ul>
      <p>
        <strong>It is something else when.</strong>
      </p>
      <ul>
        {guide.otherwise.map((line) => (
          <li>{line}</li>
        ))}
      </ul>
    </div>
  );
}

/** The key under the score table. Every number in it comes from config/scoring.yaml. */
export function ScoreKey({ first }: { first: WorkedRow | undefined }) {
  const worked = workedRow(first, signalName);
  return (
    <>
      <h3>What the columns mean</h3>
      <dl class="facts key">
        {scoreKey(SCORING, signalName).map((row) => (
          <>
            <dt>{row.term}</dt>
            <dd>{row.meaning}</dd>
          </>
        ))}
      </dl>
      {worked && <p class="note">{worked}</p>}
    </>
  );
}
