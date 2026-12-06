import { useEffect, useMemo, useRef, useState } from "preact/hooks";
import "maplibre-gl/dist/maplibre-gl.css";
import workerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url";
import {
  alertMarkers,
  fetchAlerts,
  markerNote,
  type PublicAlert,
} from "../lib/alerts";
import {
  DROUGHT_CLASSES,
  NO_DROUGHT,
  builtAsOf,
  builtCount,
  builtLine,
  builtOutlines,
  builtPoints,
  builtTotals,
  droughtByCounty,
  droughtCredit,
  droughtLevel,
  droughtLine,
  MIN_PLANT_MW,
  plantFeatures,
  plantLine,
  plantTotals,
  type BuiltSet,
  type CountyDrought,
  type DroughtSet,
  type PlantSet,
} from "../lib/context";
import { countiesOf, type CountyFeature } from "../lib/geo";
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
import { loadBuilt } from "../lib/builtset";
import { href } from "../lib/paths";
import { countyPath, READ_FIPS, STATES, type StateInfo } from "../lib/places";
import { configured, supabase } from "../lib/supabase";
import { inStates, STATE_BOX } from "../lib/states";

// Tiles and style from OpenFreeMap. See docs/services/openfreemap.md for its terms.
// The dark style, so the scale reads like a radar return on a night screen.
export const STYLE = "https://tiles.openfreemap.org/styles/dark";
const GROUND = "#0b1015";
const DROUGHT_NOTE =
  "Drought shows how short of water each county is this week. It is context for the records, not a sign of a data center.";
const PLANT_NOTE =
  "Power plants show where power is made and where new plants are planned. A plant is not a sign of a data center.";
const BUILT_NOTE =
  "Data centers already built come from OpenStreetMap, a map that volunteers keep, by way of the IM3 atlas. They are not radar records, and the map misses any that nobody has drawn.";

interface Shared {
  counties: CountyFeature[];
  counts: Map<string, number>;
  alerts: Map<string, number>;
  /** The reviewed alerts themselves. Those with a place on record are drawn as markers. */
  list: PublicAlert[];
  /** Records by county and month, for the loop. Empty where the database has no such list. */
  months: MonthCount[];
}

type Source = { setData: (data: unknown) => void };

/** What the map shows over the counties: records or drought, power plants or not, and data
 * centers already built or not. */
interface Layers {
  shade: "records" | "drought";
  drought: Map<string, CountyDrought> | null;
  plants: PlantSet | null;
  built: BuiltSet | null;
}

const LISTED = STATES.map((s) => s.code);
const PLANT_RUNNING = "#8fe3f2";
const PLANT_LAYERS = ["plants-running", "plants-planned"];
const BUILT = "#c3b8ff";
/** Outlines are drawn from this zoom in. Farther out a data center is a small dot. */
const OUTLINE_ZOOM = 11.5;
const BUILT_LAYERS = ["built-campus", "built-building", "built-edge", "built-dots"];
const MARKER = "#ffffff";
/** How many alerts one click lists before it says to zoom in. */
const POP_LIMIT = 4;

/** The state's counties as map features, colored by the counts given. */
function featuresFor(
  state: string,
  data: Shared,
  shown: Map<string, number>,
  drought: Map<string, CountyDrought> | null = null,
  watched: Set<string> = READ_FIPS,
) {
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
          watched: watched.has(fips),
          // -1 where the drought set holds no figure for the county: it is not shaded "none".
          drought:
            drought && !drought.has(fips)
              ? -1
              : droughtLevel(drought?.get(fips)?.worst ?? null),
        },
      };
    });
}

type MapLike = {
  getLayer: (id: string) => unknown;
  getSource: (id: string) => unknown;
  setPaintProperty: (layer: string, name: string, value: unknown) => void;
  setLayoutProperty: (layer: string, name: string, value: unknown) => void;
};

const recordFill = () => {
  const steps: (string | number)[] = [];
  for (const [from, color] of HEAT_STEPS) steps.push(from, color);
  return [
    "case",
    ["!", ["get", "watched"]],
    NOT_WATCHED,
    ["step", ["get", "records"], NO_RECORDS, ...steps],
  ];
};

const droughtFill = () => {
  const steps: (string | number)[] = [];
  DROUGHT_CLASSES.forEach(([, color], i) => steps.push(i + 1, color));
  return [
    "case",
    ["<", ["get", "drought"], 0],
    NOT_WATCHED,
    ["step", ["get", "drought"], NO_DROUGHT, ...steps],
  ];
};

/** Recolor the counties and show or hide the plants, without drawing the map again. */
function applyLayers(map: MapLike, state: string, layers: Layers) {
  if (!map.getLayer("heat")) return;
  const drought = layers.shade === "drought" && layers.drought !== null;
  map.setPaintProperty(
    "heat",
    "fill-color",
    drought ? droughtFill() : recordFill(),
  );
  map.setPaintProperty(
    "heat",
    "fill-opacity",
    drought ? 0.78 : ["case", ["get", "watched"], 0.9, 0.7],
  );
  map.setLayoutProperty("glow", "visibility", drought ? "none" : "visible");
  const plants = map.getSource("plants") as Source | undefined;
  if (plants && layers.plants)
    plants.setData(plantFeatures(layers.plants, state, MIN_PLANT_MW));
  for (const id of PLANT_LAYERS)
    map.setLayoutProperty(id, "visibility", layers.plants ? "visible" : "none");
  const dots = map.getSource("built") as Source | undefined;
  const outlines = map.getSource("built-outlines") as Source | undefined;
  if (dots && outlines && layers.built) {
    dots.setData(builtPoints(layers.built, state));
    outlines.setData(builtOutlines(layers.built, state));
  }
  for (const id of BUILT_LAYERS)
    map.setLayoutProperty(id, "visibility", layers.built ? "visible" : "none");
}

let shapes: Promise<CountyFeature[]> | null = null;
function loadShapes(): Promise<CountyFeature[]> {
  // The outline file can hold a state the site does not list yet. Those are never drawn.
  shapes ??= fetch(href("/geo/counties.json"))
    .then((r) => r.json())
    .then((d) => countiesOf(d.features as CountyFeature[], LISTED));
  return shapes;
}

/** Where a click on a county leads. */
type CountyLink = (
  fips: string,
  name: string,
) => { href: string; text: string } | null;

const publicCounty: CountyLink = (fips, name) => {
  const path = countyPath(fips);
  return path ? { href: href(path), text: `Open ${name} County` } : null;
};

function OneMap({
  state,
  county,
  alert,
  data,
  shown,
  layers,
  name = STATES.find((s) => s.code === state)?.name ?? state,
  watched = READ_FIPS,
  open = publicCounty,
}: {
  state: string;
  county?: string;
  /** The alert the page is about. Its marker is drawn larger. */
  alert?: number;
  data: Shared;
  /** The counts to color by: the past year, or one frame of the loop. */
  shown: Map<string, number>;
  layers: Layers;
  /** The three below are given only for a state the site does not list. See ReviewMap. */
  name?: string;
  watched?: Set<string>;
  open?: CountyLink;
}) {
  const holder = useRef<HTMLDivElement>(null);
  const source = useRef<Source | null>(null);
  const drawn = useRef<MapLike | null>(null);
  const current = useRef(layers);
  current.current = layers;
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let map: { remove: () => void } | null = null;
    let gone = false;
    const features = featuresFor(state, data, data.counts, null, watched);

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
                "fill-color": recordFill() as never,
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
          // Data centers already built, hidden until a reader turns them on. Outlines close
          // in, dots farther out. Drawn under the plants and the alerts.
          const none = { type: "FeatureCollection", features: [] } as never;
          made.addSource("built-outlines", { type: "geojson", data: none });
          made.addSource("built", { type: "geojson", data: none });
          made.addLayer({
            id: "built-campus",
            type: "line",
            source: "built-outlines",
            minzoom: OUTLINE_ZOOM,
            filter: ["==", ["get", "kind"], "campus"] as never,
            layout: { visibility: "none" },
            paint: {
              "line-color": BUILT,
              "line-width": 1,
              "line-dasharray": [3, 2],
              "line-opacity": 0.8,
            },
          });
          made.addLayer({
            id: "built-building",
            type: "fill",
            source: "built-outlines",
            minzoom: OUTLINE_ZOOM,
            filter: ["==", ["get", "kind"], "building"] as never,
            layout: { visibility: "none" },
            paint: { "fill-color": BUILT, "fill-opacity": 0.55 },
          });
          made.addLayer({
            id: "built-edge",
            type: "line",
            source: "built-outlines",
            minzoom: OUTLINE_ZOOM,
            filter: ["==", ["get", "kind"], "building"] as never,
            layout: { visibility: "none" },
            paint: { "line-color": BUILT, "line-width": 0.8 },
          });
          made.addLayer({
            id: "built-dots",
            type: "circle",
            source: "built",
            layout: { visibility: "none" },
            paint: {
              "circle-radius": [
                "interpolate",
                ["linear"],
                ["zoom"],
                5,
                1.6,
                10,
                3,
                OUTLINE_ZOOM,
                3.4,
              ] as never,
              "circle-color": BUILT,
              // Close in, a building or campus is its outline. A single point stays a dot.
              "circle-opacity": [
                "step",
                ["zoom"],
                0.85,
                OUTLINE_ZOOM,
                ["case", ["==", ["get", "kind"], "point"], 0.85, 0],
              ] as never,
              "circle-stroke-color": GROUND,
              "circle-stroke-width": [
                "step",
                ["zoom"],
                0.5,
                OUTLINE_ZOOM,
                ["case", ["==", ["get", "kind"], "point"], 0.5, 0],
              ] as never,
            },
          });
          // Power plants, hidden until a reader turns them on. Size by megawatts.
          made.addSource("plants", {
            type: "geojson",
            data: { type: "FeatureCollection", features: [] } as never,
          });
          const radius = [
            "interpolate",
            ["linear"],
            ["sqrt", ["get", "mw"]],
            0,
            2.2,
            10,
            4,
            45,
            12,
          ];
          made.addLayer({
            id: "plants-running",
            type: "circle",
            source: "plants",
            filter: ["==", ["get", "status"], "operating"] as never,
            layout: { visibility: "none" },
            paint: {
              "circle-radius": radius as never,
              "circle-color": PLANT_RUNNING,
              "circle-opacity": 0.72,
              "circle-stroke-color": GROUND,
              "circle-stroke-width": 0.6,
            },
          });
          made.addLayer({
            id: "plants-planned",
            type: "circle",
            source: "plants",
            filter: ["==", ["get", "status"], "planned"] as never,
            layout: { visibility: "none" },
            paint: {
              "circle-radius": radius as never,
              "circle-color": "rgba(0, 0, 0, 0)",
              "circle-stroke-color": "rgba(255, 255, 255, 0.85)",
              "circle-stroke-width": 1.2,
            },
          });
          // Reviewed alerts, each where its record places it. Over the plants, so one is never
          // hidden under a plant.
          made.addSource("alerts", {
            type: "geojson",
            data: {
              type: "FeatureCollection",
              features: alertMarkers(data.list, state, alert),
            } as never,
          });
          made.addLayer({
            id: "alerts",
            type: "circle",
            source: "alerts",
            paint: {
              "circle-radius": ["case", ["get", "chosen"], 8, 4.5] as never,
              "circle-color": MARKER,
              "circle-stroke-color": GROUND,
              "circle-stroke-width": ["case", ["get", "chosen"], 2.4, 1.4] as never,
            },
          });
          made.on("click", "alerts", (e) => {
            const seen = new Set<number>();
            const here = (e.features ?? [])
              .map((f) => f.properties as { id: number; headline: string })
              .filter((p) => !seen.has(p.id) && Boolean(seen.add(p.id)));
            if (!here.length) return;
            const box = document.createElement("div");
            box.className = "county-pop";
            const title = document.createElement("p");
            title.className = "pop-soft";
            title.textContent =
              here.length === 1
                ? "Reviewed alert"
                : `${here.length} reviewed alerts here`;
            box.append(title);
            for (const p of here.slice(0, POP_LIMIT)) {
              const line = document.createElement("p");
              const link = document.createElement("a");
              link.href = href(`/alert/?id=${Number(p.id)}`);
              link.textContent = String(p.headline);
              line.append(link);
              box.append(line);
            }
            if (here.length > POP_LIMIT) {
              const more = document.createElement("p");
              more.className = "pop-soft";
              more.textContent = `And ${here.length - POP_LIMIT} more. Zoom in to tell them apart.`;
              box.append(more);
            }
            new Popup({ closeButton: true, maxWidth: "300px" })
              .setLngLat(e.lngLat)
              .setDOMContent(box)
              .addTo(made);
          });
          made.on("mouseenter", "alerts", () => {
            made.getCanvas().style.cursor = "pointer";
          });
          drawn.current = made as unknown as MapLike;
          applyLayers(drawn.current, state, current.current);
          for (const id of PLANT_LAYERS) {
            made.on("click", id, (e) => {
              const p = e.features?.[0]?.properties as
                | {
                    name: string;
                    owner: string;
                    county: string;
                    status: string;
                    mw: number;
                    technology: string;
                    year: number | null;
                    stage: string | null;
                  }
                | undefined;
              if (!p) return;
              const box = document.createElement("div");
              box.className = "county-pop";
              const title = document.createElement("p");
              title.className = "pop-title";
              title.textContent = p.name;
              const line = document.createElement("p");
              line.textContent = plantLine({
                ...p,
                mw: Number(p.mw),
                year: p.year === null ? null : Number(p.year),
              });
              const who = document.createElement("p");
              who.className = "pop-soft";
              who.textContent = `${p.owner}. ${p.county} County.`;
              box.append(title, line, who);
              new Popup({ closeButton: true, maxWidth: "280px" })
                .setLngLat(e.lngLat)
                .setDOMContent(box)
                .addTo(made);
            });
            made.on("mouseenter", id, () => {
              made.getCanvas().style.cursor = "pointer";
            });
          }
          for (const id of ["built-dots", "built-building"]) {
            made.on("click", id, (e) => {
              const onAlert = made
                .queryRenderedFeatures(e.point)
                .some(
                  (f) =>
                    f.layer.id === "alerts" || PLANT_LAYERS.includes(f.layer.id),
                );
              if (onAlert) return;
              const found = made.queryRenderedFeatures(e.point, {
                layers: ["built-dots"],
              });
              // A click on a building can land on its dot too. One popup, from the dot.
              if (id === "built-building" && found.length) return;
              const p = (found[0] ?? e.features?.[0])?.properties as
                | {
                    name: string | null;
                    operator: string | null;
                    county: string | null;
                    kind: string;
                    sqft: number | null;
                  }
                | undefined;
              if (!p) return;
              const box = document.createElement("div");
              box.className = "county-pop";
              const title = document.createElement("p");
              title.className = "pop-title";
              title.textContent = p.name || "Data center, not named on the map";
              box.append(title);
              const line = document.createElement("p");
              line.textContent = builtLine({
                kind: p.kind,
                sqft: p.sqft ? Number(p.sqft) : null,
              });
              box.append(line);
              const who = [p.operator, p.county].filter(Boolean).join(". ");
              if (who) {
                const soft = document.createElement("p");
                soft.className = "pop-soft";
                soft.textContent = `${who}.`;
                box.append(soft);
              }
              const from = document.createElement("p");
              from.className = "pop-soft";
              from.textContent =
                "Already built. From OpenStreetMap by way of the IM3 atlas. Not a radar record.";
              box.append(from);
              new Popup({ closeButton: true, maxWidth: "280px" })
                .setLngLat(e.lngLat)
                .setDOMContent(box)
                .addTo(made);
            });
            made.on("mouseenter", id, () => {
              made.getCanvas().style.cursor = "pointer";
            });
          }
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
            const onMark = made
              .queryRenderedFeatures(e.point)
              .some(
                (f) =>
                  PLANT_LAYERS.includes(f.layer.id) ||
                  f.layer.id === "alerts" ||
                  f.layer.id === "built-dots" ||
                  f.layer.id === "built-building",
              );
            if (onMark) return;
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
            const now = current.current;
            if (now.shade === "drought" && now.drought) {
              const dry = document.createElement("p");
              dry.textContent = droughtLine(now.drought.get(p.fips));
              box.append(dry);
            }
            const to = p.watched ? open(p.fips, p.name) : null;
            if (to) {
              const link = document.createElement("a");
              link.href = to.href;
              link.textContent = to.text;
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
      drawn.current = null;
      map?.remove();
    };
  }, [state, county, alert, data]);

  // A frame of the loop, or drought figures arriving, recolors the counties.
  useEffect(() => {
    source.current?.setData({
      type: "FeatureCollection",
      features: featuresFor(state, data, shown, layers.drought, watched),
    });
  }, [shown, layers.drought]);

  useEffect(() => {
    if (drawn.current) applyLayers(drawn.current, state, layers);
  }, [layers]);

  return (
    <figure class="heat">
      <div
        ref={holder}
        class="heat-canvas"
        role="img"
        aria-label={
          (layers.shade === "drought"
            ? `Map of ${name} counties shaded by drought this week.`
            : `Map of ${name} counties shaded by records gathered in the past year.`) +
          (alertMarkers(data.list, state).length
            ? " White markers are reviewed alerts."
            : "")
        }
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

/** The key's line for a reviewed alert's marker. */
function MarkerKey() {
  return (
    <li>
      <b class="dot alert" aria-hidden="true" />
      Reviewed alert
    </li>
  );
}

function DroughtKey({
  set,
  states,
  markers,
}: {
  set: DroughtSet;
  states: string[];
  markers: boolean;
}) {
  return (
    <div class="heat-key drought" aria-label="Key">
      <span class="heat-key-title">Drought this week</span>
      <ol class="heat-scale">
        {DROUGHT_CLASSES.map(([code, color, label]) => (
          <li>
            <i style={{ background: color }} />
            {code} {label.toLowerCase()}
          </li>
        ))}
      </ol>
      <ul class="heat-other">
        <li>
          <i style={{ background: NO_DROUGHT }} />
          None
        </li>
        {states.some((s) => !set.states[s]) && (
          <li>
            <i style={{ background: NOT_WATCHED }} />
            No drought figure read
          </li>
        )}
        {markers && <MarkerKey />}
      </ul>
      <p class="heat-credit">
        {states
          .filter((s) => set.states[s])
          .map((s) => droughtCredit(set, s))
          .filter((v, i, a) => a.indexOf(v) === i)
          .join(" ")}{" "}
        A county takes the worst class that covers at least half of it.
      </p>
    </div>
  );
}

function PlantKey({ set, states }: { set: PlantSet; states: string[] }) {
  const fmt = (n: number) => Math.round(n).toLocaleString("en-US");
  return (
    <div class="plant-key" aria-label="Power plant key">
      <ul class="heat-other">
        <li>
          <b class="dot running" aria-hidden="true" />
          Power plant running
        </li>
        <li>
          <b class="dot planned" aria-hidden="true" />
          Planned
        </li>
        <li class="plant-size">
          Size shows megawatts. Plants of {MIN_PLANT_MW} MW or more are drawn.
        </li>
      </ul>
      <p class="heat-credit">
        {states
          .filter((s) => set.plants.some((p) => p.state === s))
          .map((s) => {
            const t = plantTotals(set, s);
            const name = STATES.find((x) => x.code === s)?.name ?? s;
            return `${name}: ${fmt(t.running)} plants running, ${fmt(t.runningMw)} MW; ${fmt(t.planned)} planned, ${fmt(t.plannedMw)} MW.`;
          })
          .join(" ")}{" "}
        {set.credit}
      </p>
    </div>
  );
}

function BuiltKey({ set, states }: { set: BuiltSet; states: string[] }) {
  const asOf = builtAsOf(set);
  return (
    <div class="plant-key" aria-label="Key for data centers already built">
      <ul class="heat-other">
        <li>
          <b class="dot built" aria-hidden="true" />
          Data center already built
        </li>
        <li class="plant-size">
          Zoom in for the outline of each building. A dashed line is a campus.
        </li>
      </ul>
      <p class="heat-credit">
        {states
          .map((s) => {
            const name = STATES.find((x) => x.code === s)?.name ?? s;
            return `${name}: ${builtCount(builtTotals(set, s))}.`;
          })
          .join(" ")}{" "}
        A campus and the buildings on it are counted apart.{" "}
        {asOf ? `Atlas file of ${asOf}. ` : ""}
        Source: <a href={set.atlas}>IM3 Open Source Data Center Atlas</a>,
        Pacific Northwest National Laboratory, from OpenStreetMap. ©{" "}
        <a href="https://www.openstreetmap.org/copyright">
          OpenStreetMap contributors
        </a>
        , <a href={set.license_url}>Open Database License</a>.
      </p>
    </div>
  );
}

function LayerControls({
  shade,
  setShade,
  plants,
  setPlants,
  built,
  setBuilt,
  waiting,
  failed,
}: {
  shade: Layers["shade"];
  setShade: (s: Layers["shade"]) => void;
  plants: boolean;
  setPlants: (on: boolean) => void;
  built: boolean;
  setBuilt: (on: boolean) => void;
  waiting: boolean;
  failed: boolean;
}) {
  return (
    <fieldset class="layers">
      <legend>Shade counties by</legend>
      <label>
        <input
          type="radio"
          name="shade"
          checked={shade === "records"}
          onChange={() => setShade("records")}
        />
        Records gathered
      </label>
      <label>
        <input
          type="radio"
          name="shade"
          checked={shade === "drought"}
          onChange={() => setShade("drought")}
        />
        Drought this week
      </label>
      <label class="layers-plants">
        <input
          type="checkbox"
          checked={plants}
          onChange={(e) => setPlants((e.target as HTMLInputElement).checked)}
        />
        Show power plants
      </label>
      <label>
        <input
          type="checkbox"
          checked={built}
          onChange={(e) => setBuilt((e.target as HTMLInputElement).checked)}
        />
        Show data centers already built
      </label>
      {waiting && <span class="layers-wait">Loading</span>}
      {failed && <span class="layers-wait">That layer did not load.</span>}
    </fieldset>
  );
}

function Key({ markers = false }: { markers?: boolean }) {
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
        {markers && <MarkerKey />}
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
  const inScope = (fips: string) => inStates(fips, states);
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

const RECORDS_ONLY: Layers = {
  shade: "records",
  drought: null,
  plants: null,
  built: null,
};

/**
 * One state the site does not list, for the reviewer desk.
 *
 * The page that draws it hands the state in. This file holds no such state itself, so no public
 * page can draw one. The counts come from the reviewers' own function, which answers nobody
 * else: db/migrations/20261203000002_held_states.sql.
 */
export function ReviewMap({
  state,
  open,
}: {
  state: StateInfo;
  open: CountyLink;
}) {
  const [data, setData] = useState<Shared | null>(null);
  const [error, setError] = useState(false);
  const watched = useMemo(
    () =>
      new Set(
        state.counties
          .filter((c) => state.read_counties.includes(c.name))
          .map((c) => c.fips),
      ),
    [state],
  );

  useEffect(() => {
    if (!configured) return;
    Promise.all([
      fetch(href("/geo/counties.json"))
        .then((r) => r.json())
        .then((d) => countiesOf(d.features as CountyFeature[], [state.code])),
      supabase.rpc("review_county_record_counts").then(({ data, error }) => {
        if (error) throw error;
        return (data ?? []) as CountyCount[];
      }),
    ])
      .then(([counties, counts]) =>
        setData({
          counties,
          counts: new Map(counts.map((c) => [c.county_fips, c.records])),
          alerts: new Map(),
          list: [],
          months: [],
        }),
      )
      .catch(() => setError(true));
  }, [state]);

  if (!configured) return null;
  if (error) return <p class="note">The map did not load.</p>;
  if (!data) return <div class="heat-wait" aria-hidden="true" />;
  return (
    <section class="heat-maps on-paper">
      <div class="heat-grid">
        <OneMap
          state={state.code}
          data={data}
          shown={data.counts}
          layers={RECORDS_ONLY}
          name={state.name}
          watched={watched}
          open={open}
        />
      </div>
      <Key />
    </section>
  );
}

/** Every listed state, or one state, or one county within its state. */
export default function HeatMaps({
  state,
  county,
  alert,
  figures = false,
  built = false,
  paper = false,
}: {
  state?: string;
  county?: string;
  /** The alert the page is about, where there is one. */
  alert?: number;
  figures?: boolean;
  /** Start with the data centers already built drawn. */
  built?: boolean;
  /** The map sits on a paper page, outside the night band, so its words take the ink. */
  paper?: boolean;
}) {
  const [data, setData] = useState<Shared | null>(null);
  const [error, setError] = useState(false);
  const [frame, setFrame] = useState(12);
  const [shade, setShade] = useState<Layers["shade"]>("records");
  const [showPlants, setShowPlants] = useState(false);
  const [droughtSet, setDroughtSet] = useState<DroughtSet | null>(null);
  const [plantSet, setPlantSet] = useState<PlantSet | null>(null);
  const [showBuilt, setShowBuilt] = useState(false);
  const [builtSet, setBuiltSet] = useState<BuiltSet | null>(null);
  const [waiting, setWaiting] = useState(false);
  const [layerFailed, setLayerFailed] = useState(false);

  // A layer's figures are fetched the first time a reader asks for it, never before.
  const fetchSet = async <T,>(want: string): Promise<T | null> => {
    setWaiting(true);
    setLayerFailed(false);
    const { data, error } = await supabase.rpc("context_set", { want });
    setWaiting(false);
    if (error || !data) {
      setLayerFailed(true);
      return null;
    }
    return data as T;
  };
  const chooseShade = (s: Layers["shade"]) => {
    setShade(s);
    if (s === "drought" && !droughtSet)
      fetchSet<DroughtSet>("drought").then((d) => d && setDroughtSet(d));
  };
  const choosePlants = (on: boolean) => {
    setShowPlants(on);
    if (on && !plantSet)
      fetchSet<PlantSet>("power_plants").then((d) => d && setPlantSet(d));
  };
  const chooseBuilt = (on: boolean) => {
    setShowBuilt(on);
    if (!on || builtSet) return;
    setWaiting(true);
    setLayerFailed(false);
    // The same copy the check under an alert's map reads, so a page asks for it once.
    loadBuilt().then((d) => {
      setWaiting(false);
      if (d) setBuiltSet(d);
      else setLayerFailed(true);
    });
  };
  // An alert's own page holds its place against the built data centers, so it draws them.
  useEffect(() => {
    if (built) chooseBuilt(true);
  }, [built]);
  const droughtMap = useMemo(
    () => (droughtSet ? droughtByCounty(droughtSet) : null),
    [droughtSet],
  );
  const layers = useMemo<Layers>(
    () => ({
      shade,
      drought: shade === "drought" ? droughtMap : null,
      plants: showPlants ? plantSet : null,
      built: showBuilt ? builtSet : null,
    }),
    [shade, droughtMap, showPlants, plantSet, showBuilt, builtSet],
  );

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
          list: alerts,
          months,
        });
      })
      .catch(() => setError(true));
  }, []);

  if (!configured) return null;
  if (error) return <p class="note">The map did not load.</p>;
  if (!data) return <div class="heat-wait" aria-hidden="true" />;
  const states = state ? [state] : LISTED;
  const months = loopMonths(new Date());
  const looping = data.months.length > 0 && frame < months.length - 1;
  const shown = looping
    ? countsThrough(data.months, months[frame])
    : data.counts;
  const markers = markerNote(data.list, states);
  return (
    <section
      class={
        (states.length > 2
          ? "heat-maps two three"
          : states.length > 1
            ? "heat-maps two"
            : "heat-maps") + (paper ? " paper" : "")
      }
    >
      {figures && <Figures data={data} states={states} />}
      <div class="heat-grid">
        {states.map((s) => (
          <OneMap
            state={s}
            county={county}
            alert={alert}
            data={data}
            shown={shown}
            layers={layers}
          />
        ))}
      </div>
      <LayerControls
        shade={shade}
        setShade={chooseShade}
        plants={showPlants}
        setPlants={choosePlants}
        built={showBuilt}
        setBuilt={chooseBuilt}
        waiting={waiting}
        failed={layerFailed}
      />
      {data.months.length > 0 && shade === "records" && (
        <Loop months={months} frame={frame} setFrame={setFrame} />
      )}
      {shade === "drought" && droughtSet ? (
        <DroughtKey set={droughtSet} states={states} markers={markers !== ""} />
      ) : (
        <Key markers={markers !== ""} />
      )}
      {showPlants && plantSet && <PlantKey set={plantSet} states={states} />}
      {showBuilt && builtSet && <BuiltKey set={builtSet} states={states} />}
      <p class="heat-note">
        {shade === "drought" ? DROUGHT_NOTE : MAP_NOTE}
        {markers ? ` ${markers}` : ""}
        {showPlants ? ` ${PLANT_NOTE}` : ""}
        {showBuilt ? ` ${BUILT_NOTE}` : ""}
      </p>
    </section>
  );
}
