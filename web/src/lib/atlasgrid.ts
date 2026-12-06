// Transmission lines and water service areas, as the radar keeps them from the IM3 atlas's map
// tiles: whole steps of the tile grid across the world, each path as its first point and then
// each step to the next. This file turns them back into places and answers two questions about
// a spot: which line runs nearest, and whose water service area it lies in. Kept apart from the
// map so it can be tested without a browser.
//
// Both are context. Neither is a radar record, and a line or a water system that is there says
// nothing about a new data center.

export interface TileSource {
  url: string;
  retrieved_at: string;
  file_last_modified?: string | null;
}

interface TileSet {
  credit: string;
  atlas: string;
  /** The tile zoom the rows were read at, and how many grid steps span the world there. */
  zoom: number;
  grid: number;
  sources: TileSource[];
}

/** [volts, packed path]. Volts are 0 where the map gives none. */
export type PackedLine = [number, number[]];
/** [number of the name in the state's names, or -1, packed rings with the outer ring first]. */
export type PackedArea = [number, number[][]];

export interface LineSet extends TileSet {
  license: string;
  license_url: string;
  states: Record<string, { lines: PackedLine[] }>;
}

export interface AreaSet extends TileSet {
  /** The year the Survey's map stands for. */
  mapped_year: number;
  states: Record<string, { names: string[]; areas: PackedArea[] }>;
}

const EARTH_M = 40_075_016.686;

/** A grid point as longitude and latitude, to five places. */
export function lonLat(grid: number, x: number, y: number): [number, number] {
  const lon = (x / grid) * 360 - 180;
  const lat =
    (Math.atan(Math.sinh(Math.PI * (1 - (2 * y) / grid))) * 180) / Math.PI;
  return [Math.round(lon * 1e5) / 1e5, Math.round(lat * 1e5) / 1e5];
}

/** A longitude and latitude as a grid point, not rounded. */
export function gridPoint(
  grid: number,
  lon: number,
  lat: number,
): [number, number] {
  const rad = (lat * Math.PI) / 180;
  return [
    ((lon + 180) / 360) * grid,
    ((1 - Math.asinh(Math.tan(rad)) / Math.PI) / 2) * grid,
  ];
}

/** A packed path as grid points. */
export function unpack(packed: number[]): [number, number][] {
  const out: [number, number][] = [];
  let x = 0;
  let y = 0;
  for (let i = 0; i + 1 < packed.length; i += 2) {
    x += packed[i];
    y += packed[i + 1];
    out.push([x, y]);
  }
  return out;
}

/** "230 kV", or "34.5 kV". Empty where the map gives no voltage. */
export function kilovolts(volts: number): string {
  if (!volts) return "";
  const kv = volts / 1000;
  return `${Number.isInteger(kv) ? kv : Math.round(kv * 10) / 10} kV`;
}

/** One state's lines as map features. */
export function lineFeatures(set: LineSet, state: string) {
  const lines = set.states[state]?.lines ?? [];
  return {
    type: "FeatureCollection" as const,
    features: lines.map(([volts, packed]) => ({
      type: "Feature" as const,
      properties: { volts, kv: kilovolts(volts) },
      geometry: {
        type: "LineString" as const,
        coordinates: unpack(packed).map(([x, y]) => lonLat(set.grid, x, y)),
      },
    })),
  };
}

/** One state's water service areas as map features. An area a tile's edge cuts is in pieces. */
export function areaFeatures(set: AreaSet, state: string) {
  const part = set.states[state];
  return {
    type: "FeatureCollection" as const,
    features: (part?.areas ?? []).map(([name, rings]) => ({
      type: "Feature" as const,
      properties: { name: name >= 0 ? (part.names[name] ?? "") : "" },
      geometry: {
        type: "Polygon" as const,
        coordinates: rings.map((ring) =>
          unpack(ring).map(([x, y]) => lonLat(set.grid, x, y)),
        ),
      },
    })),
  };
}

/** How many lines and how many named suppliers a state's part holds. */
export function lineCount(set: LineSet, state: string): number {
  return set.states[state]?.lines.length ?? 0;
}
export function supplierCount(set: AreaSet, state: string): number {
  return set.states[state]?.names.length ?? 0;
}

/** The newest date the atlas's site gave for a tile, as "November 14, 2026". */
export function tilesAsOf(set: { sources: TileSource[] }): string {
  let newest = 0;
  for (const s of set.sources) {
    const t = Date.parse(s.file_last_modified ?? "");
    if (!Number.isNaN(t) && t > newest) newest = t;
  }
  return newest
    ? new Date(newest).toLocaleDateString("en-US", {
        timeZone: "UTC",
        year: "numeric",
        month: "long",
        day: "numeric",
      })
    : "";
}

/** How far the check looks for a line. */
export const LINE_REACH_M = 5000;

export interface NearLine {
  volts: number;
  meters: number;
}

/** The nearest line within reach of a spot, or null. */
export function nearestLine(
  set: LineSet,
  state: string,
  lon: number,
  lat: number,
): NearLine | null {
  const lines = set.states[state]?.lines;
  if (!lines) return null;
  const [px, py] = gridPoint(set.grid, lon, lat);
  // One grid step in meters at this latitude. The grid is square on the map, so one figure
  // serves both ways.
  const step = (EARTH_M * Math.cos((lat * Math.PI) / 180)) / set.grid;
  const reach = LINE_REACH_M / step;
  let best = reach * reach;
  let found: number | null = null;
  for (const [volts, packed] of lines) {
    let ax = packed[0];
    let ay = packed[1];
    for (let i = 2; i + 1 < packed.length; i += 2) {
      const bx = ax + packed[i];
      const by = ay + packed[i + 1];
      const dx = bx - ax;
      const dy = by - ay;
      const len = dx * dx + dy * dy;
      const t = len
        ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / len))
        : 0;
      const ex = ax + t * dx - px;
      const ey = ay + t * dy - py;
      const d = ex * ex + ey * ey;
      // Of two lines as near, the one with a voltage on the map is the better answer.
      if (d < best || (d === best && volts && !found)) {
        best = d;
        found = volts;
      }
      ax = bx;
      ay = by;
    }
  }
  return found === null ? null : { volts: found, meters: Math.sqrt(best) * step };
}

/** The names of the water service areas a spot lies in. An area whose name the radar holds
 * back gives an empty name. */
export function areasAt(
  set: AreaSet,
  state: string,
  lon: number,
  lat: number,
): string[] {
  const part = set.states[state];
  if (!part) return [];
  const [px, py] = gridPoint(set.grid, lon, lat);
  const names: string[] = [];
  for (const [name, rings] of part.areas) {
    let inside = false;
    for (const packed of rings) {
      // Even-odd over every ring, so a hole is outside.
      let ax = packed[0];
      let ay = packed[1];
      for (let i = 2; i + 1 < packed.length; i += 2) {
        const bx = ax + packed[i];
        const by = ay + packed[i + 1];
        if (ay > py !== by > py && px < ((bx - ax) * (py - ay)) / (by - ay) + ax)
          inside = !inside;
        ax = bx;
        ay = by;
      }
    }
    if (!inside) continue;
    const text = name >= 0 ? (part.names[name] ?? "") : "";
    if (!names.includes(text)) names.push(text);
  }
  return names;
}

function about(meters: number): string {
  if (meters < 950)
    return `about ${Math.max(50, Math.round(meters / 50) * 50)} meters`;
  return `about ${(Math.round(meters / 100) / 10).toFixed(1)} km`;
}

/** The nearest line in words. It says what the map draws there, and nothing about power on
 * offer: a line passing a place is not a connection to it. */
export function nearLineText(found: NearLine | null): string {
  if (!found)
    return "The map draws no transmission line within 5 km of the marker.";
  const what = found.volts
    ? `a ${kilovolts(found.volts)} line`
    : "a line with no voltage given";
  return `The nearest transmission line on the map is ${what}, ${about(found.meters)} away.`;
}

/** The water service areas at a spot, in words. The name is the Survey's own: its map can
 * give a wholesaler's name to land another utility serves, so the sentence says whose name
 * it is and does not say who supplies the place. */
export function areasText(names: string[], year: number): string {
  const named = names.filter(Boolean);
  const map = `The U.S. Geological Survey's ${year} map puts the marker`;
  // The radar keeps the map at one level of detail, where the smallest areas are lost.
  if (!names.length)
    return `At the detail the radar keeps, the U.S. Geological Survey's ${year} map shows no public water service area at the marker.`;
  if (!named.length)
    return `${map} in a public water service area whose name the radar does not show.`;
  const list =
    named.length === 1
      ? named[0]
      : `${named.slice(0, -1).join(", ")} and ${named[named.length - 1]}`;
  return `${map} in the water service area it names ${list}.`;
}

/** Where the two come from, said once wherever they are shown. */
export const AROUND_SOURCE =
  "Lines from OpenStreetMap and service areas from the Survey, both by way of the IM3 atlas and good to about 40 meters. The Survey's name can be a wholesaler's and not the utility that bills a place. A line or a water system near a place is not a sign of a data center.";
