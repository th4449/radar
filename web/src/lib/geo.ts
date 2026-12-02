// Counties within a distance of a ZIP. The outlines and ZIP points are Census Bureau files the
// site serves from /geo/: see scripts/build_geo.py. A ZIP's point is the center the Census
// Bureau gives its ZIP code area. Distances are measured from that point to a county's edge.

export type LatLon = [number, number];

export interface CountyFeature {
  type: "Feature";
  properties: { fips: string; name: string; state: string };
  geometry:
    | { type: "Polygon"; coordinates: number[][][] }
    | { type: "MultiPolygon"; coordinates: number[][][][] };
}

export interface NearCounty {
  fips: string;
  name: string;
  state: string;
  miles: number;
}

/** The choices on the sign-up form. The database accepts these and no others. */
export const MILE_CHOICES = [
  { miles: 0, label: "Only the county the ZIP is in" },
  { miles: 10, label: "Within 10 miles" },
  { miles: 25, label: "Within 25 miles" },
  { miles: 50, label: "Within 50 miles" },
  { miles: 100, label: "Within 100 miles" },
] as const;

const EARTH_MILES = 3958.8;

/** Great circle distance in miles. */
export function milesBetween(a: LatLon, b: LatLon): number {
  const rad = Math.PI / 180;
  const dLat = (b[0] - a[0]) * rad;
  const dLon = (b[1] - a[1]) * rad;
  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(a[0] * rad) * Math.cos(b[0] * rad) * Math.sin(dLon / 2) ** 2;
  return 2 * EARTH_MILES * Math.asin(Math.sqrt(h));
}

function polygons(geometry: CountyFeature["geometry"]): number[][][][] {
  return geometry.type === "Polygon"
    ? [geometry.coordinates]
    : geometry.coordinates;
}

/** Ray casting on [lon, lat] rings. */
function inRing(x: number, y: number, ring: number[][]): boolean {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i];
    const [xj, yj] = ring[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi)
      inside = !inside;
  }
  return inside;
}

/** Miles from a point to a county: 0 inside it, else to its nearest edge. */
export function milesToCounty(point: LatLon, county: CountyFeature): number {
  const [lat0, lon0] = point;
  const shapes = polygons(county.geometry);
  for (const rings of shapes) {
    if (
      inRing(lon0, lat0, rings[0]) &&
      !rings.slice(1).some((hole) => inRing(lon0, lat0, hole))
    ) {
      return 0;
    }
  }
  // A flat projection around the point, true to about a percent at these distances.
  const mx =
    Math.cos((lat0 * Math.PI) / 180) * ((2 * Math.PI * EARTH_MILES) / 360);
  const my = (2 * Math.PI * EARTH_MILES) / 360;
  let best = Infinity;
  for (const rings of shapes) {
    for (const ring of rings) {
      for (let i = 1; i < ring.length; i++) {
        const ax = (ring[i - 1][0] - lon0) * mx;
        const ay = (ring[i - 1][1] - lat0) * my;
        const bx = (ring[i][0] - lon0) * mx;
        const by = (ring[i][1] - lat0) * my;
        const dx = bx - ax;
        const dy = by - ay;
        const len = dx * dx + dy * dy;
        const t =
          len === 0 ? 0 : Math.max(0, Math.min(1, -(ax * dx + ay * dy) / len));
        const d = Math.hypot(ax + t * dx, ay + t * dy);
        if (d < best) best = d;
      }
    }
  }
  return best;
}

/** The counties within so many miles of a point, nearest first. */
export function countiesWithin(
  point: LatLon | undefined,
  miles: number,
  counties: CountyFeature[],
): NearCounty[] {
  if (!point) return [];
  return counties
    .map((c) => ({ ...c.properties, miles: milesToCounty(point, c) }))
    .filter((c) => c.miles <= miles)
    .sort((a, b) => a.miles - b.miles || a.name.localeCompare(b.name));
}

let loaded: Promise<{
  counties: CountyFeature[];
  zips: Record<string, LatLon>;
}> | null = null;

/** The counties of the states given. The outline file can hold a state the site does not list. */
export function countiesOf(
  counties: CountyFeature[],
  states: string[],
): CountyFeature[] {
  return counties.filter((c) => states.includes(c.properties.state));
}

/** The two files, fetched once, when the sign-up form first needs them. Only the counties of
 * the states given are kept, so a ZIP reaches no county in a state the site does not list. */
export function loadPlaces(base: (path: string) => string, states: string[]) {
  loaded ??= Promise.all([
    fetch(base("/geo/counties.json")).then((r) => r.json()),
    fetch(base("/geo/zips.json")).then((r) => r.json()),
  ]).then(([c, z]) => ({
    counties: countiesOf(c.features as CountyFeature[], states),
    zips: z,
  }));
  return loaded;
}
