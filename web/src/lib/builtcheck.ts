// A place on a radar record, held against the data centers that already stand. A check, not a
// record: the built data centers come from OpenStreetMap by way of the IM3 atlas, and the radar
// counts nothing from them. Kept apart from the map so it can be tested without a browser.

import type { BuiltSet } from "./context.ts";

/** How far the check looks for the nearest one, and how far it counts neighbors. */
export const REACH_M = 5000;
export const NEAR_M = 2000;

export interface BuiltOne {
  /** The radar's id for it, where the stored set gives one. */
  id?: string;
  name: string | null;
  operator: string | null;
  kind: "point" | "building" | "campus";
}

export interface BuiltNear {
  /** The building or campus whose outline the spot falls inside. A building comes first. */
  on: BuiltOne | null;
  /** The nearest one within reach, measured to its outline, or to its point if it has none. */
  nearest: (BuiltOne & { meters: number }) | null;
  /** Buildings and single points within NEAR_M. A campus is not counted beside its buildings. */
  near: number;
}

type Ring = [number, number][];

const M_PER_DEG = 111_320;

/** Meters east and north of the spot, close enough over a few kilometers. */
function flat(lon: number, lat: number, at: [number, number]): [number, number] {
  return [
    (lon - at[0]) * M_PER_DEG * Math.cos((at[1] * Math.PI) / 180),
    (lat - at[1]) * M_PER_DEG,
  ];
}

function polygons(type: string, coordinates: unknown): Ring[][] {
  if (!Array.isArray(coordinates)) return [];
  return (type === "MultiPolygon" ? coordinates : [coordinates]) as Ring[][];
}

/** Is the origin inside the rings? Even-odd, so a hole is outside. */
function holds(rings: [number, number][][]): boolean {
  let inside = false;
  for (const ring of rings)
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [xi, yi] = ring[i];
      const [xj, yj] = ring[j];
      if (yi > 0 !== yj > 0 && 0 < ((xj - xi) * (0 - yi)) / (yj - yi) + xi)
        inside = !inside;
    }
  return inside;
}

/** Meters from the origin to the nearest edge of the rings. */
function toEdge(rings: [number, number][][]): number {
  let best = Infinity;
  for (const ring of rings)
    for (let i = 0; i + 1 < ring.length; i++) {
      const [ax, ay] = ring[i];
      const [bx, by] = ring[i + 1];
      const dx = bx - ax;
      const dy = by - ay;
      const len = dx * dx + dy * dy;
      const t = len ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / len)) : 0;
      best = Math.min(best, Math.hypot(ax + t * dx, ay + t * dy));
    }
  return best;
}

/** Meters from a spot to an outline: 0 inside it, otherwise to its nearest edge. */
export function metersToOutline(
  o: { type: string; coordinates: unknown },
  lon: number,
  lat: number,
): number {
  const at: [number, number] = [lon, lat];
  let meters = Infinity;
  for (const polygon of polygons(o.type, o.coordinates)) {
    const rings = polygon.map((ring) => ring.map(([x, y]) => flat(x, y, at)));
    if (holds(rings)) return 0;
    meters = Math.min(meters, toEdge(rings));
  }
  return meters;
}

/** Meters between two places, close enough over a few kilometers. */
export function metersBetween(
  a: [number, number],
  b: [number, number],
): number {
  const [x, y] = flat(a[0], a[1], b);
  return Math.hypot(x, y);
}

/** What stands at and around a spot, among one state's built data centers. */
export function builtNear(
  set: BuiltSet,
  state: string,
  lon: number,
  lat: number,
): BuiltNear {
  const at: [number, number] = [lon, lat];
  let on: BuiltOne | null = null;
  let nearest: (BuiltOne & { meters: number }) | null = null;
  const closer = (one: BuiltOne, meters: number) => {
    if (meters <= REACH_M && (!nearest || meters < nearest.meters))
      nearest = { ...one, meters };
  };

  for (const o of set.outlines) {
    if (o.state !== state) continue;
    const one = { id: o.id, name: o.name, operator: o.operator, kind: o.kind };
    let meters = Infinity;
    for (const polygon of polygons(o.type, o.coordinates)) {
      const rings = polygon.map((ring) =>
        ring.map(([x, y]) => flat(x, y, at)),
      );
      if (holds(rings)) {
        meters = 0;
        if (!on || (on.kind === "campus" && o.kind === "building")) on = one;
        break;
      }
      meters = Math.min(meters, toEdge(rings));
    }
    closer(one, meters);
  }

  let near = 0;
  for (const p of set.places) {
    if (p.state !== state) continue;
    const [x, y] = flat(p.lon, p.lat, at);
    const meters = Math.hypot(x, y);
    if (p.kind !== "campus" && meters <= NEAR_M) near += 1;
    if (p.kind === "point")
      closer({ id: p.id, name: p.name, operator: p.operator, kind: p.kind }, meters);
  }
  return { on, nearest, near };
}

/** "about 400 meters" or "about 1.2 km". */
export function about(meters: number): string {
  if (meters < 950) return `about ${Math.max(50, Math.round(meters / 50) * 50)} meters`;
  return `about ${(Math.round(meters / 100) / 10).toFixed(1)} km`;
}

function called(one: BuiltOne): string {
  if (!one.name) return "one the map does not name";
  return one.operator && !one.name.toLowerCase().includes(one.operator.toLowerCase())
    ? `${one.name}, ${one.operator}`
    : one.name;
}

/** The check in words. It says what stands there. It does not say what the record is about.
 * A campus is land, and a map can draw it before its buildings are done, so the words are the
 * atlas's and not "already stands". */
export function builtNearLine(found: BuiltNear): string {
  const around =
    found.near === 0
      ? ""
      : found.near === 1
        ? " One stands within 2 km."
        : ` ${found.near} stand within 2 km.`;
  if (found.on)
    return found.on.kind === "campus"
      ? `The marker falls inside a campus the atlas maps as a data center: ${called(found.on)}.${around}`
      : `The marker falls on a data center that already stands: ${called(found.on)}.${around}`;
  if (found.nearest)
    return `The nearest data center already built is ${called(found.nearest)}, ${about(found.nearest.meters)} away.${around}`;
  return "No data center already built stands within 5 km of the marker.";
}

/** Where the check's list comes from, said once wherever the check is shown. */
export const BUILT_CHECK_SOURCE =
  "Checked against OpenStreetMap by way of the IM3 atlas. A volunteer map can miss a data center, and one that stands says nothing about a new one.";
