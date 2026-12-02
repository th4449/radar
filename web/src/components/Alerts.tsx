import { useEffect, useState } from "preact/hooks";
import { fetchAlerts, recordCount, type PublicAlert } from "../lib/alerts";
import { localDay, problem } from "../lib/format";
import { countyName, whereLine } from "../lib/places";
import { stageLine } from "../lib/stages";
import { configured } from "../lib/supabase";
import { href } from "../lib/paths";

interface Props {
  state?: string;
  county?: string;
}

export function AlertLine({
  alert,
  county,
}: {
  alert: PublicAlert;
  county?: boolean;
}) {
  return (
    <li class="alert">
      <h3>
        <a href={href(`/alert/?id=${alert.alert_id}`)}>{alert.headline}</a>
      </h3>
      <p>
        Reviewed. Published {localDay(alert.published_at)}.{" "}
        {county
          ? countyName(alert.county_fips)
          : whereLine(alert.state, alert.county_fips)}
        . {recordCount(alert.sources.length)}.{" "}
        {stageLine(alert.sources.map((r) => r.signal_type))}
      </p>
    </li>
  );
}

/** The reviewed alerts for the whole site, a state or a county, as a list. The heat map is
 * drawn by the page. */
export default function Alerts({ state, county }: Props) {
  const [alerts, setAlerts] = useState<PublicAlert[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!configured) return;
    fetchAlerts({ state, county })
      .then(setAlerts)
      .catch((failed) => setError(problem(failed)));
  }, [state, county]);

  if (!configured) {
    return (
      <p class="warn">
        This version of the site is not connected to the alert database.
      </p>
    );
  }
  if (error) return <p class="warn">The alerts did not load. {error}</p>;
  if (!alerts) return <p class="note">Loading.</p>;
  if (alerts.length === 0) {
    return (
      <p>
        No reviewed alert has been published
        {county ? " for this county" : state ? " for this state" : ""} yet. That
        does not mean nothing is planned, only that no group of records has
        passed review.
      </p>
    );
  }

  return (
    <>
      <ol class="alerts">
        {alerts.map((alert) => (
          <AlertLine alert={alert} county={Boolean(county)} />
        ))}
      </ol>
    </>
  );
}
