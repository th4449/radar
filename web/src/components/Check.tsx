// What a reviewer needs beside a record: where to look and what to check. The words come
// from lib/guidance.

import type { Guide } from "../lib/guidance";

/** What to check for one record, and where to look. */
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
        <strong>Check.</strong>
      </p>
      <ul>
        {guide.check.map((line) => (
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
