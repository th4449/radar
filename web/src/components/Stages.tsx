import { HEAT_STEPS } from "../lib/heat";
import { stageLine, stagesOf } from "../lib/stages";

/** Five stages on a rule, the ones with records marked in the scale's colors. */
export function StageTrack({ types }: { types: string[] }) {
  const marks = stagesOf(types);
  return (
    <figure class="stages">
      <ol>
        {marks.map((m, i) => (
          <li class={m.records > 0 ? "reached" : ""}>
            <i
              style={
                m.records > 0 ? { background: HEAT_STEPS[i][1] } : undefined
              }
            />
            <strong>{m.stage.name}</strong>
            <span>
              {m.records > 0
                ? `${m.records} ${m.records === 1 ? "record" : "records"}`
                : "None yet"}
            </span>
          </li>
        ))}
      </ol>
      <figcaption>
        {stageLine(types)} A stage with a record means a record of that kind
        exists: {marks.map((m) => m.stage.means).join("; ")}. It does not mean
        the project has passed that point.
      </figcaption>
    </figure>
  );
}
