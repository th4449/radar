// Where a reviewed alert is drawn on the map, and what the map says about its markers. Kept
// apart from the map and from the database client so it can be tested without a browser.

import type { PublicAlert } from "./alerts.ts";

/** [longitude, latitude] when the alert's site has a point on record. */
export function pointOf(alert: PublicAlert): [number, number] | null {
  const g = alert.geometry;
  if (!g || g.type !== "Point" || !Array.isArray(g.coordinates)) return null;
  const [lng, lat] = g.coordinates as unknown[];
  if (typeof lng !== "number" || typeof lat !== "number") return null;
  if (lng < -180 || lng > 180 || lat < -90 || lat > 90) return null;
  return [lng, lat];
}

/** A reviewed alert as a marker on the map. */
export interface AlertMarker {
  type: "Feature";
  geometry: { type: "Point"; coordinates: [number, number] };
  properties: { id: number; headline: string; chosen: boolean };
}

/** One state's alerts that have a place on record. The alert a page is about comes last, so it
 * is drawn over the others. An alert with no place is in the page's list and not on the map. */
export function alertMarkers(
  alerts: PublicAlert[],
  state: string,
  chosen?: number,
): AlertMarker[] {
  const out: AlertMarker[] = [];
  for (const alert of alerts) {
    const at = alert.state === state ? pointOf(alert) : null;
    if (!at) continue;
    out.push({
      type: "Feature",
      geometry: { type: "Point", coordinates: at },
      properties: {
        id: alert.alert_id,
        headline: alert.headline,
        chosen: alert.alert_id === chosen,
      },
    });
  }
  return out.sort(
    (a, b) => Number(a.properties.chosen) - Number(b.properties.chosen),
  );
}

/** What the map says about its markers. Empty when it draws none. */
export function markerNote(alerts: PublicAlert[], states: string[]): string {
  const here = alerts.filter((a) => states.includes(a.state));
  const placed = here.filter((a) => pointOf(a) !== null).length;
  if (placed === 0) return "";
  const what =
    "A white marker is a reviewed alert, drawn where its public record places it.";
  if (placed === here.length) return what;
  return `${what} ${placed} of ${here.length} reviewed alerts have a place on record.`;
}

/** What an alert's own page says about its marker. A record can give no place. */
export function ownMarkerLine(alert: PublicAlert): string {
  return pointOf(alert) !== null
    ? "The larger white marker is where this alert's record places it."
    : "This alert's record gives no place, so the map draws no marker for it.";
}
