import { useEffect, useState } from "preact/hooks";
import {
  describe,
  fitCounties,
  type Choices,
  type Frequency,
} from "../lib/choices";
import {
  countiesWithin,
  loadPlaces,
  MILE_CHOICES,
  type NearCounty,
} from "../lib/geo";
import { href } from "../lib/paths";
import {
  coverageOf,
  partlyRead,
  READ_FIPS,
  STATES,
  STATES_AND,
  STATES_OR,
  stateIsRead,
} from "../lib/places";

interface Props {
  value: Choices;
  onChange: (next: Choices) => void;
}

function toggle(list: string[], item: string, on: boolean): string[] {
  return on ? [...new Set([...list, item])] : list.filter((x) => x !== item);
}

const STATE_ORDER = STATES.map((s) => s.code);

function names(list: NearCounty[]): string {
  const words = list.map((c) => c.name);
  if (words.length <= 2) return words.join(" and ");
  return `${words.slice(0, -1).join(", ")} and ${words[words.length - 1]}`;
}

/** A ZIP and a distance. The counties they reach are worked out here and shown before saving. */
function ZipFields({ value, onChange }: Props) {
  const [zip, setZip] = useState(value.zip ?? "");
  const [miles, setMiles] = useState<number>(value.miles ?? 25);
  const [found, setFound] = useState<NearCounty[] | null>(null);
  const [problem, setProblem] = useState("");

  // A saved sign-up arrives after the form is drawn. Take its ZIP and miles when it does.
  useEffect(() => {
    if (value.zip && value.zip !== zip) setZip(value.zip);
    if (value.miles != null && value.miles !== miles) setMiles(value.miles);
  }, [value.zip, value.miles]);

  useEffect(() => {
    if (!/^\d{5}$/.test(zip)) {
      setFound(null);
      setProblem("");
      onChange({ ...value, zip: zip || "", miles, counties: [], states: [] });
      return;
    }
    let live = true;
    loadPlaces(href, STATE_ORDER)
      .then(({ counties, zips }) => {
        if (!live) return;
        const point = zips[zip];
        if (!point) {
          setFound([]);
          setProblem(
            `That ZIP is not within 100 miles of ${STATES_OR}, or it is not a ZIP we know.`,
          );
          onChange({ ...value, zip, miles, counties: [], states: [] });
          return;
        }
        const near = countiesWithin(point, miles, counties);
        setFound(near);
        setProblem(
          near.length === 0
            ? `That ZIP is outside ${STATES_AND}. Choose a distance that reaches into them.`
            : "",
        );
        const states = STATE_ORDER.filter((code) =>
          near.some((c) => c.state === code),
        );
        onChange({
          ...value,
          zip,
          miles,
          counties: near.map((c) => c.fips),
          states,
        });
      })
      .catch(
        () =>
          live &&
          setProblem(
            "The ZIP list did not load. Try again, or choose by state.",
          ),
      );
    return () => {
      live = false;
    };
  }, [zip, miles]);

  const read = (found ?? []).filter((c) => READ_FIPS.has(c.fips));
  return (
    <fieldset>
      <legend>Where</legend>
      <div class="zip-row">
        <div>
          <label for="zip">ZIP code</label>
          <input
            id="zip"
            inputMode="numeric"
            autocomplete="postal-code"
            maxLength={5}
            pattern="[0-9]{5}"
            value={zip}
            onInput={(e) =>
              setZip(
                (e.target as HTMLInputElement).value
                  .replace(/\D/g, "")
                  .slice(0, 5),
              )
            }
          />
        </div>
        <div>
          <label for="miles">How far beyond it</label>
          <select
            id="miles"
            value={String(miles)}
            onChange={(e) =>
              setMiles(Number((e.target as HTMLSelectElement).value))
            }
          >
            {MILE_CHOICES.map((c) => (
              <option value={String(c.miles)}>{c.label}</option>
            ))}
          </select>
        </div>
      </div>
      {problem && <p class="warn">{problem}</p>}
      {found && found.length > 0 && (
        <p aria-live="polite">
          {found.length === 1
            ? "This covers "
            : `This covers ${found.length} counties: `}
          {names(found)}
          {found.length === 1 ? " County" : ""}.{" "}
          {read.length === found.length
            ? "The radar reads records for all of them today."
            : read.length === 0
              ? "The radar does not read records for any of them yet. Alerts start when it does."
              : `The radar reads records for ${names(read)} today, not yet for the others.`}
        </p>
      )}
    </fieldset>
  );
}

/** Where, how often, and for a state sign-up the optional county list. Shared by the signup
 * and account pages. */
export function ChoiceFields({ value, onChange }: Props) {
  const set = (patch: Partial<Choices>) =>
    onChange(fitCounties({ ...value, ...patch }));
  const summary = describe(value);
  const byZip = value.zip != null;

  return (
    <>
      <fieldset class="mode">
        <legend>Choose your area</legend>
        <label class="inline">
          <input
            type="radio"
            name="mode"
            checked={byZip}
            onChange={() =>
              onChange({
                ...value,
                zip: "",
                miles: 25,
                counties: [],
                states: [],
              })
            }
          />
          <span>By ZIP code</span>
        </label>
        <label class="inline">
          <input
            type="radio"
            name="mode"
            checked={!byZip}
            onChange={() =>
              onChange({
                ...value,
                zip: null,
                miles: null,
                counties: [],
                states: [],
              })
            }
          />
          <span>By state</span>
        </label>
      </fieldset>

      {byZip ? (
        <ZipFields value={value} onChange={onChange} />
      ) : (
        <fieldset>
          <legend>Which states</legend>
          {STATES.map((state) => (
            <label class="inline">
              <input
                type="checkbox"
                checked={value.states.includes(state.code)}
                onChange={(e) =>
                  set({
                    states: toggle(
                      value.states,
                      state.code,
                      (e.target as HTMLInputElement).checked,
                    ),
                  })
                }
              />
              <span>
                {state.name}
                {!stateIsRead(state.code) && (
                  <span class="note">
                    {" "}
                    No {state.name} record source is read yet. Alerts start when
                    one is.
                  </span>
                )}
                {partlyRead(state) && (
                  <span class="note"> {coverageOf(state)}</span>
                )}
              </span>
            </label>
          ))}
        </fieldset>
      )}

      <fieldset>
        <legend>How often</legend>
        {(
          [
            [
              "weekly",
              "A weekly digest. Nothing is sent in a week with no alert.",
            ],
            ["each", "An email for each alert, when it is published."],
          ] as [Frequency, string][]
        ).map(([kind, words]) => (
          <label class="inline">
            <input
              type="radio"
              name="frequency"
              checked={value.frequency === kind}
              onChange={() => set({ frequency: kind })}
            />
            <span>{words}</span>
          </label>
        ))}
      </fieldset>

      {!byZip &&
        STATES.filter((state) => value.states.includes(state.code)).map(
          (state) => {
            const picked = state.counties.filter((c) =>
              value.counties.includes(c.fips),
            ).length;
            return (
              <details>
                <summary>
                  Only some {state.name} counties
                  {picked > 0 ? ` (${picked} chosen)` : " (optional)"}
                </summary>
                <p class="note">
                  Tick none to get every {state.name} alert. The radar watches{" "}
                  {state.counties.length} {state.name} counties.
                </p>
                <div class="columns">
                  {state.counties.map((county) => (
                    <label class="inline">
                      <input
                        type="checkbox"
                        checked={value.counties.includes(county.fips)}
                        onChange={(e) =>
                          set({
                            counties: toggle(
                              value.counties,
                              county.fips,
                              (e.target as HTMLInputElement).checked,
                            ),
                          })
                        }
                      />
                      <span>{county.name}</span>
                    </label>
                  ))}
                </div>
              </details>
            );
          },
        )}

      {summary && (
        <p aria-live="polite">
          <strong>You will get:</strong> {summary}
        </p>
      )}
    </>
  );
}
