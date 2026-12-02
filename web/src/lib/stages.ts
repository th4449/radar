// How far an alert's paper trail reaches. Each stage is a kind of public record that tends to
// come at a point in a project's life. A stage with a record says a record of that kind exists.
// It does not say the project has passed that point, or that there is a project at all.

export interface Stage {
  key: string;
  name: string;
  /** What a record at this stage is, in a reader's words. */
  means: string;
  types: string[];
}

export const STAGES: Stage[] = [
  {
    key: "land",
    name: "Land",
    means: "a company on record buying land",
    types: ["entity_land_purchase"],
  },
  {
    key: "local",
    name: "Local approval",
    means: "a city or county agenda, a land-use application, or a tax abatement notice",
    types: ["agenda_keyword", "zoning_application", "abatement_notice"],
  },
  {
    key: "utilities",
    name: "Power and water",
    means: "a utility filing, a transmission case or a water well",
    types: ["transmission_filing", "commission_docket", "well_report"],
  },
  {
    key: "permits",
    name: "State permits",
    means: "an air permit for backup generators or plant equipment",
    types: ["air_permit"],
  },
  {
    key: "site_work",
    name: "Site work",
    means: "a stormwater notice, filed before ground is broken",
    types: ["stormwater_notice"],
  },
];

export interface StageMark {
  stage: Stage;
  records: number;
}

/** Each stage with the number of records of its kinds. */
export function stagesOf(types: string[]): StageMark[] {
  return STAGES.map((stage) => ({
    stage,
    records: types.filter((t) => stage.types.includes(t)).length,
  }));
}

/** "Records at 3 of 5 stages: local approval, power and water and state permits." */
export function stageLine(types: string[]): string {
  const reached = stagesOf(types).filter((m) => m.records > 0);
  if (reached.length === 0) return "No record yet at any of the five stages.";
  const names = reached.map((m) => m.stage.name.toLowerCase());
  const list =
    names.length === 1
      ? names[0]
      : `${names.slice(0, -1).join(", ")} and ${names[names.length - 1]}`;
  return `Records at ${reached.length} of ${STAGES.length} stages: ${list}.`;
}
