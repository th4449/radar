import { useEffect, useRef, useState } from "preact/hooks";
import "maplibre-gl/dist/maplibre-gl.css";
import workerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url";
import { fetchAlerts, type PublicAlert } from "../lib/alerts";
import type { CountyFeature } from "../lib/geo";
import {
  countyLine,
  HEAT_STEPS,
  MAP_NOTE,
  NO_RECORDS,
  NOT_WATCHED,
  countsThrough,
  loopMonths,
  monthName,
  stepLabel,
  type CountyCount,
  type MonthCount,
} from "../lib/heat";
import { href } from "../lib/paths";
import { countyPath, READ_FIPS, STATES } from "../lib/places";
import { configured, supabase } from "../lib/supabase";
import { STATE_BOX } from "./AlertMap";

// Tiles and style from OpenFreeMap. See docs/services/openfreemap.md for its terms.
// The dark style, so the scale reads like a radar return on a night screen.
export const STYLE = "https://tiles.openfreemap.org/styles/dark";
const GROUND = "#0b1015";

interface Shared {
  counties: CountyFeature[];
  counts: Map<string, number>;
  alerts: Map<string, number>;
  /** Records by county and month, for the loop. Empty where the database has no such list. */
  months: MonthCount[];
}

type Source = { setData: (data: unknown) => void };

/** The state's counties as map features, colored by the counts given. */
function featuresFor(state: string, data: Shared, shown: Map<string, number>) {
  return data.counties
    .filter((c) => c.properties.state === state)
    .map((c) => {
      const fips = c.properties.fips;
      return {
        ...c,
        id: Number(fips),
        properties: {
          ...c.properties,
          records: shown.get(fips) ?? 0,
          total: data.counts.get(fips) ?? 0,
          alerts: data.alerts.get(fips) ?? 0,
          watched: READ_FIPS.has(fips),
        },
      };
    });
}

let shapes: Promise<CountyFeature[]> | null = null;
function loadShapes(): Promise<CountyFeature[]> {
  shapes ??= fetch(href("/geo/counties.json"))
    .then((r) => r.json())
    .then((d) => d.features as CountyFeature[]);
  return shapes;
}

function OneMap({
  state,
  county,
  data,
  shown,
}: {
  state: string;
  county?: string;
  data: Shared;
  /** The counts to color by: the past year, or one frame of the loop. */
  shown: Map<string, number>;
}) {
  const holder = useRef<HTMLDivElement>(null);
  const source = useRef<Source | null>(null);
  const [failed, setFailed] = useState(false);
  const name = STATES.find((s) => s.code === state)?.name ?? state;

  useEffect(() => {
    let map: { remove: () => void } | null = null;
    let gone = false;
    const features = featuresFor(state, data, data.counts);

    import("maplibre-gl")
      .then(({ Map, NavigationControl, LngLatBounds, Popup, setWorkerUrl }) => {
        if (gone || !holder.current) return;
        setWorkerUrl(workerUrl);
        // Frame the chosen county, else the state's own counties.
        const chosen =
          county && features.find((f) => f.properties.fips === county);
        const bounds = new LngLatBounds();
        const walk = (c: unknown): void => {
          if (Array.isArray(c) && typeof c[0] === "number")
            bounds.extend(c as [number, number]);
          else if (Array.isArray(c)) c.forEach(walk);
        };
        if (chosen) walk(chosen.geometry.coordinates);
        else for (const f of features) walk(f.geometry.coordinates);
        if (bounds.isEmpty()) {
          const box = STATE_BOX[state];
          bounds.extend([box[0], box[1]]).extend([box[2], box[3]]);
        }
        const made = new Map({
          container: holder.current,
          style: STYLE,
          bounds,
          fitBoundsOptions: chosen
            ? { padding: 60, maxZoom: 7.6 }
            : { padding: 12 },
          cooperativeGestures: true,
          attributionControl: { compact: true },
        });
        map = made;
        made.addControl(
          new NavigationControl({ showCompass: false }),
          "top-right",
        );
        made.on("error", () => setFailed(true));
        made.on("load", () => {
          // The sweep and range rings, over the map and under its buttons and popups.
          const sweep = document.createElement("div");
          sweep.className = "sweep";
          sweep.setAttribute("aria-hidden", "true");
          made.getCanvasContainer().insertAdjacentElement("afterend", sweep);
          // Credits folded to their button, as on a narrow screen. They open on a click.
          holder.current
            ?.querySelector(".maplibregl-ctrl-attrib")
            ?.classList.remove("maplibregl-compact-show");
          // Under the place names, so towns stay readable on a dark county.
          const firstLabel = made
            .getStyle()
            .layers.find((l) => l.type === "symbol")?.id;
          made.addSource("counties", {
            type: "geojson",
            data: { type: "FeatureCollection", features } as never,
          });
          source.current = made.getSource("counties") as unknown as Source;
          // A veil over everything outside the state: the world with the state's counties cut out.
          const holes: number[][][] = [];
          for (const f of features) {
            const polys =
              f.geometry.type === "Polygon"
                ? [f.geometry.coordinates]
                : f.geometry.coordinates;
            for (const rings of polys) holes.push(rings[0]);
          }
          made.addSource("outside", {
            type: "geojson",
            data: {
              type: "Feature",
              properties: {},
              geometry: {
                type: "Polygon",
                coordinates: [
                  [
                    [-179, -85],
                    [179, -85],
                    [179, 85],
                    [-179, 85],
                    [-179, -85],
                  ],
                  ...holes,
                ],
              },
            } as never,
          });
          made.addLayer(
            {
              id: "outside",
              type: "fill",
              source: "outside",
              paint: { "fill-color": GROUND, "fill-opacity": 0.8 },
            },
            firstLabel,
          );
          const steps: (string | number)[] = [];
          for (const [from, color] of HEAT_STEPS) steps.push(from, color);
          made.addLayer(
            {
              id: "heat",
              type: "fill",
              source: "counties",
              paint: {
                "fill-color": [
                  "case",
                  ["!", ["get", "watched"]],
                  NOT_WATCHED,
                  ["step", ["get", "records"], NO_RECORDS, ...steps],
                ] as never,
                "fill-opacity": ["case", ["get", "watched"], 0.9, 0.7] as never,
              },
            },
            firstLabel,
          );
          // A soft bloom around each county with records, like a return on a radar screen.
          made.addLayer(
            {
              id: "glow",
              type: "line",
              source: "counties",
              filter: [
                "all",
                ["get", "watched"],
                [">", ["get", "records"], 0],
              ] as never,
              paint: {
                "line-color": [
                  "step",
                  ["get", "records"],
                  NO_RECORDS,
                  ...steps,
                ] as never,
                "line-width": 7,
                "line-blur": 6,
                "line-opacity": 0.55,
              },
            },
            "heat",
          );
          made.addLayer(
            {
              id: "edges",
              type: "line",
              source: "counties",
              paint: {
                "line-color": [
                  "case",
                  ["get", "watched"],
                  "rgba(196, 226, 240, 0.34)",
                  "rgba(196, 226, 240, 0.12)",
                ] as never,
                "line-width": 0.6,
              },
            },
            firstLabel,
          );
          made.addLayer({
            id: "focus",
            type: "line",
            source: "counties",
            paint: {
              "line-color": "#ffffff",
              "line-width": [
                "case",
                ["==", ["get", "fips"], county ?? ""],
                2.4,
                ["boolean", ["feature-state", "hover"], false],
                1.6,
                0,
              ] as never,
            },
          });
          let hovered: number | null = null;
          made.on("mousemove", "heat", (e) => {
            const id = e.features?.[0]?.id as number | undefined;
            if (id === undefined || id === hovered) return;
            if (hovered !== null)
              made.setFeatureState(
                { source: "counties", id: hovered },
                { hover: false },
              );
            hovered = id;
            made.setFeatureState({ source: "counties", id }, { hover: true });
            made.getCanvas().style.cursor = "pointer";
          });
          made.on("mouseleave", "heat", () => {
            if (hovered !== null)
              made.setFeatureState(
                { source: "counties", id: hovered },
                { hover: false },
              );
            hovered = null;
            made.getCanvas().style.cursor = "";
          });
          made.on("click", "heat", (e) => {
            const p = e.features?.[0]?.properties as
              | {
                  fips: string;
                  name: string;
                  total: number;
                  alerts: number;
                  watched: boolean;
                }
              | undefined;
            if (!p) return;
            const box = document.createElement("div");
            box.className = "county-pop";
            const line = document.createElement("p");
            line.textContent = countyLine(
              `${p.name} County`,
              Number(p.total),
              Number(p.alerts),
              Boolean(p.watched),
            );
            box.append(line);
            const path = countyPath(p.fips);
            if (p.watched && path) {
              const link = document.createElement("a");
              link.href = href(path);
              link.textContent = `Open ${p.name} County`;
              box.append(link);
            }
            new Popup({ closeButton: true, maxWidth: "260px" })
              .setLngLat(e.lngLat)
              .setDOMContent(box)
              .addTo(made);
          });
        });
      })
      .catch(() => setFailed(true));

    return () => {
      gone = true;
      source.current = null;
      map?.remove();
    };
  }, [state, county, data]);

  // A frame of the loop recolors the counties without drawing the map again.
  useEffect(() => {
    source.current?.setData({
      type: "FeatureCollection",
      features: featuresFor(state, data, shown),
    });
  }, [shown]);

  return (
    <figure class="heat">
      <div
        ref={holder}
        class="heat-canvas"
        role="img"
        aria-label={`Map of ${name} counties shaded by records gathered in the past year.`}
      />
      <figcaption>{name}</figcaption>
      {failed && (
        <p class="note">
          The map did not load. The counts are on each county's page.
        </p>
      )}
    </figure>
  );
}

function Key() {
  return (
    <div class="heat-key" aria-label="Key">
      <span class="heat-key-title">Records in the past year</span>
      <ol class="heat-scale">
        {HEAT_STEPS.map(([, color], i) => (
          <li>
            <i style={{ background: color }} />
            {stepLabel(i)}
          </li>
        ))}
      </ol>
      <ul class="heat-other">
        <li>
          <i style={{ background: NO_RECORDS }} />
          None
        </li>
        <li>
          <i class="unread" style={{ background: NOT_WATCHED }} />
          Not read yet
        </li>
      </ul>
    </div>
  );
}

function Loop({
  months,
  frame,
  setFrame,
}: {
  months: string[];
  frame: number;
  setFrame: (f: number) => void;
}) {
  const [playing, setPlaying] = useState(false);
  const last = months.length - 1;
  useEffect(() => {
    if (!playing) return;
    const timer = window.setInterval(() => {
      setFrame(frame >= last ? last : frame + 1);
      if (frame + 1 >= last) setPlaying(false);
    }, 900);
    return () => window.clearInterval(timer);
  }, [playing, frame]);
  const play = () => {
    if (frame >= last) setFrame(0);
    setPlaying(!playing);
  };
  return (
    <div class="loop">
      <button type="button" class="loop-play" onClick={play}>
        {playing ? "Pause" : "Play the past year"}
      </button>
      <input
        type="range"
        min={0}
        max={last}
        value={frame}
        aria-label="Month"
        aria-valuetext={monthName(months[frame])}
        onInput={(e) => {
          setPlaying(false);
          setFrame(Number((e.target as HTMLInputElement).value));
        }}
      />
      <output>
        {frame === last
          ? "The past twelve months"
          : `${monthName(months[0])} through ${monthName(months[frame])}`}
      </output>
    </div>
  );
}

function Figures({ data, states }: { data: Shared; states: string[] }) {
  const inScope = (fips: string) =>
    states.some((s) => fips.startsWith(s === "TX" ? "48" : "26"));
  let records = 0;
  let places = 0;
  for (const [fips, n] of data.counts) {
    if (inScope(fips) && n > 0) {
      records += n;
      places += 1;
    }
  }
  let alerts = 0;
  for (const [fips, n] of data.alerts) if (inScope(fips)) alerts += n;
  const fmt = (n: number) => n.toLocaleString("en-US");
  return (
    <dl class="figures">
      <div>
        <dd>{fmt(records)}</dd>
        <dt>public records gathered in the past year</dt>
      </div>
      <div>
        <dd>{fmt(places)}</dd>
        <dt>
          {places === 1
            ? "county where they gathered"
            : "counties where they gathered"}
        </dt>
      </div>
      <div>
        <dd>{fmt(alerts)}</dd>
        <dt>
          {alerts === 1
            ? "reviewed alert published"
            : "reviewed alerts published"}
        </dt>
      </div>
    </dl>
  );
}

/** Texas and Michigan, or one state, or one county within its state. */
export default function HeatMaps({
  state,
  county,
  figures = false,
}: {
  state?: string;
  county?: string;
  figures?: boolean;
}) {
  const [data, setData] = useState<Shared | null>(null);
  const [error, setError] = useState(false);
  const [frame, setFrame] = useState(12);

  useEffect(() => {
    if (!configured) return;
    Promise.all([
      loadShapes(),
      supabase.rpc("county_record_counts").then(({ data, error }) => {
        if (error) throw error;
        return (data ?? []) as CountyCount[];
      }),
      fetchAlerts({}).catch(() => [] as PublicAlert[]),
      supabase
        .rpc("county_record_counts_by_month")
        .then(({ data, error }) =>
          error ? [] : ((data ?? []) as MonthCount[]),
        ),
    ])
      .then(([counties, counts, alerts, months]) => {
        const byAlert = new Map<string, number>();
        for (const a of alerts)
          byAlert.set(a.county_fips, (byAlert.get(a.county_fips) ?? 0) + 1);
        setData({
          counties,
          counts: new Map(counts.map((c) => [c.county_fips, c.records])),
          alerts: byAlert,
          months,
        });
      })
      .catch(() => setError(true));
  }, []);

  if (!configured) return null;
  if (error) return <p class="note">The map did not load.</p>;
  if (!data) return <div class="heat-wait" aria-hidden="true" />;
  const states = state ? [state] : ["TX", "MI"];
  const months = loopMonths(new Date());
  const looping = data.months.length > 0 && frame < months.length - 1;
  const shown = looping
    ? countsThrough(data.months, months[frame])
    : data.counts;
  return (
    <section class={states.length > 1 ? "heat-maps two" : "heat-maps"}>
      {figures && <Figures data={data} states={states} />}
      <div class="heat-grid">
        {states.map((s) => (
          <OneMap state={s} county={county} data={data} shown={shown} />
        ))}
      </div>
      {data.months.length > 0 && (
        <Loop months={months} frame={frame} setFrame={setFrame} />
      )}
      <Key />
      <p class="heat-note">{MAP_NOTE}</p>
    </section>
  );
}
