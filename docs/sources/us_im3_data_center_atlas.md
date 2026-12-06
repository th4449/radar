# IM3 Open Source Data Center Atlas, existing data centers

- Source id: `us_im3_data_center_atlas`
- Site: https://immm-sfa.github.io/datacenter-atlas/
- Checked: December 5, 2026
- Result: **allowed. Switched on December 6, 2026,** on the owner's word to go live. The data is open under the Open Database License and the atlas's own site publishes no robots file. It runs once a month, on the 20th at 08:30 UTC.
- Layer: context

## What it is

A research data set of the IM3 project at Pacific Northwest National Laboratory. It maps data centers that stand today in the United States. The atlas takes them from OpenStreetMap, a map that volunteers keep. It also publishes where a model places new data centers by 2035, with transmission lines, water service areas and fiber density as layers of its own map.

The owner asked on December 5, 2026 to bring in its data and functions "where allowed and useful".

## What was verified

- **The data license.** The atlas's record in the MSD-LIVE repository gives the license as the Open Database License 1.0, because the rows come from OpenStreetMap. Anyone may copy, use and adapt the data. Three duties follow. Credit OpenStreetMap's contributors. Say the data is under the license. Keep any adapted database that is given to others under the same license.
- **The citation the atlas asks for.** Mongird, K., Thurber, T., Vernon, C., Burleyson, C., Akdemir, K. Z., & Rice, J. (2026). IM3 Open Source Data Center Atlas (v2026.11.02) [Data set]. MSD-LIVE Data Repository. https://doi.org/10.57931/17054299
- **The code license.** The atlas's code is on GitHub as `IMMM-SFA/datacenter-atlas` under a BSD 2-Clause license held by Battelle. Read at commit `472c679`. The radar copies none of its code.
- **Robots rules, the atlas's site.** `https://immm-sfa.github.io/robots.txt` answered 404. The host publishes none.
- **Robots rules, MSD-LIVE.** `https://data.msdlive.org/robots.txt` answered 502. A robots file that cannot be read is a closed door. No program of the radar's asks that host for anything. Its record page was read once with a web reading tool, for the license and the citation.
- **The two files the atlas's own map loads,** both from `immm-sfa.github.io/datacenter-atlas/`:
  - `im3_datacenter_centroids.geojson`: one point for each data center. 497,573 bytes, 1,850 rows, last changed November 14, 2026. SHA-256 `b55d72a8a5887a2d1d0390894eced810f06b789ecc2a5652b4675c82a2bfd28c`.
  - `im3_datacenter_footprints.geojson`: the outline of each building and campus. 1,397,092 bytes, 2,008 rows. SHA-256 `68dd8aa5bf025bc75338607d0056ed6624a325bb33b8308662d1f9faa5945d6f`.
- **Fields,** the same in both: state, county, operator, name, floor or land area in square feet, and type. A type is a point, a building or a campus.
- **The radar's three states,** from the point file:

| State | Buildings | Campuses | Single points | Outlines |
|---|---|---|---|---|
| Virginia | 377 | 9 | 6 | 415 |
| Texas | 205 | 12 | 3 | 238 |
| Michigan | 10 | 1 | 1 | 12 |

Loudoun County holds 228 of Virginia's rows and Prince William County 72. A campus and the buildings on it are separate rows, so the columns are not added.

- **The repository's own data file is older.** `im3_us_data_center_locations.gpkg` in the GitHub repository is the February 2026 version. The radar reads the two files the site serves.

## What the radar uses, and what it leaves

- **Used: existing data centers in Texas, Virginia and Michigan.** A layer over the map. A dot from far out, the outline of each building close in, a dashed line for a campus. Pointing at one or clicking it gives the name, the size, the operator and the county, and says the row is not a radar record. A click also links to the data center's own page.
- **Used: the same rows as figures.** A state's page and a county's page count them: buildings, campuses and single points, the ground the building outlines cover, and a table by county or by operator. Ground covered is not floor space. The pages link to the atlas's own download.
- **Used: transmission lines and water service areas.** Each is a source of its own, with its own publisher and terms. See `us_im3_transmission_lines.md` and `us_im3_water_service_areas.md`.
- **Left out: the 2035 locations.** They are a model's forecast. The site counts records and predicts nothing. The collector never reads those files, and a test holds it to that. Two more things stand in the way. The forecast's record at DataCite lists no license, and its files sit at MSD-LIVE, which is closed to programs. The owner decides.
- **Left out for now: fiber provider density.** The atlas builds it from the Federal Communications Commission's broadband map. Three things were found on December 5, 2026. The file is 91 MB and would be read each month. Reading it needs a new library on both sides, for the six-sided grid it comes in. And no written terms for reusing the Commission's availability data were found, though the Commission offers it for public download. It can be built on the owner's word.
- **Never a signal.** OpenStreetMap is not a public record. A row here makes no signal, joins no site and counts toward no county's shade.

## Names

OpenStreetMap's operator field can hold a person's name. The atlas says it removes such rows. The radar adds its own check.

- **Operators.** The three states' rows named 64 operators on December 5, 2026. Each was read and each is a company. They are listed in the collector. An operator that is not on the list is not shown until a person has read it and added it.
- **Facility names.** On the owner's word of December 5, 2026, a facility shows the name the atlas's own map shows. The first build held back 19 of 479 names that did not plainly read as a facility. All 19 were read that day and each is a facility. Nothing now stands between a name tag on OpenStreetMap and the page, so a name that is a person's would show. The atlas says it removes such rows.

## The check on a record's place

On the owner's word of December 5, 2026, the site holds each record's place against this list.

- **What it says.** One line, in one of four forms: the marker falls on a data center that already stands, it falls inside a campus the atlas maps as a data center, the nearest one is so far away with so many within 2 km, or none stands within 5 km. Distance is measured to a building's or campus's outline.
- **Where.** Under the map on a public alert's page, where the built data centers are drawn from the start. And beside each record on the reviewer's page, with the reason a record has no place where it has none.
- **What it is not.** It is not a signal and no score reads it. It cannot show a marker is right. It shows what stands at and around it. The line ends by saying the list is a volunteer map and that a data center that stands says nothing about a new one.
- **Kept apart.** The check is worked out in the reader's browser from the set. Nothing from the atlas is written into a radar record.
- **Run by hand on the 48 live places, December 5, 2026.** Of the 39 Virginia places that are not on the County's stand-in shape, 4 fall inside a mapped campus, 24 are within 1 km of a built data center, 6 are between 1 and 5 km and 5 have none within 5 km. The 5 on the stand-in are 3.9 km from the nearest. Texas: one place falls inside a mapped campus, two are 1.4 and 2.4 km from the nearest and one has none within 5 km.
- **One thing it turned up.** Alert 50's place comes from well reports whose owner is Amazon Data Services, in Carson County, Texas. It falls inside a campus OpenStreetMap names Fermi Matador. Two sources name two parties for one piece of land. Nobody has looked into why.

## One data center's page

On the owner's word of December 6, 2026. The owner asked that a reader can point at a data center and see whose it is, and click it to see the money, the tax breaks and the officials around it.

- **An address for each row.** Processing gives every point and every outline an id made from its state, its kind and its place to five decimal places, such as `va-bdb498d171`. An outline takes the id of the point of the same kind, name and operator that lies inside it. The id is not OpenStreetMap's and the atlas publishes none. It changes if a mapper moves the building.
- **One campus under two counties.** The atlas lists a campus that crosses a county line once for each county, with the same outline. The first hosted build stopped on one, at the Bexar and Medina county line in Texas. Rows that differ only in the county now share one address, and the page names both counties. Two outlines at one place that differ in anything else still stop the build.
- **The page,** `/data-center/?id=...`, says what the atlas says and then lists what the radar holds, tied by rule. `web/src/lib/datacenter.ts` holds the rules and `web/tests/datacenter.test.ts` holds them to it.
- **Alerts by place.** The owner chose the rule: a reviewed alert whose place is inside the building's or campus's outline is on the site. One within 500 meters is nearby, with the distance, and is not assigned. A row that is a single point has no outline and nothing is placed on it. Each alert is then held against the atlas: the page says whether the alert names the operator.
- **Agreements and money by company.** See `va_vedp_exemption_agreements.md` and `us_qpq_data_center_feed.md`.
- **Still never a signal.** A tie is worked out in the reader's browser. Nothing from the atlas is written into a radar record, no score reads a tie and no count includes one.
- **What the atlas cannot give.** It names an operator and nothing more. No record the radar holds says who developed or built a data center, and the page says so.
- **Not built:** a way for a reviewer to correct a tie. A wrong tie is fixed in the rules or in `config/company_ties.yaml`.

## How the collector works

See `collectors/us/im3_data_center_atlas.py`, `existing_data_centers` in `pipeline/context.py` and the map in `web/src/components/HeatMap.tsx`.

1. Once a month, two requests: the point file and the outline file.
2. Keep the rows for Texas, Virginia and Michigan. Round coordinates to five places, about a meter.
3. Store that extract in place of each file, with the file's address, size, hash and the date the site says it last changed. The whole file is not kept. The three states' extract is about 94 KB of points and 297 KB of outlines.
4. Processing writes the newest extract to `public.context_sets` as `existing_data_centers`, with the credit and the license. The map fetches it only when a reader turns the layer on.
5. A file whose layout has changed, or that holds no row for one of the three states, stops the run.

Every place the rows are shown says: "© OpenStreetMap contributors, Open Database License", with the atlas named and linked. The method page carries the full citation.

## What was not verified

- The rows against any other list. The atlas says its list is as complete as the volunteers' map. A data center nobody has drawn is missing, and a building drawn years ago may have changed hands.
- Whether a row marked as a data center is one. That is the volunteers' tag.
- How often the atlas refreshes its files. The point file's date is November 14, 2026 and the version is named 2026.11.02.
- The layer on a phone.

## For the owner

- **Switched on December 6, 2026:** `method: http` in `config/sources.yaml`, the collector's line in `collectors/run.py` and `.github/workflows/collect-us-im3-data-center-atlas.yml`. To switch it off, undo those three.
- **The license reaches what the radar gives out.** The extract the map fetches is an adapted database under the Open Database License. That is stated in the set itself, in the map's key and on the method page. It does not reach the radar's own records, which are kept apart.
- **The layer is on from the start on one state's, county's or alert's map,** since December 5, 2026, when the owner asked for as much of the atlas on the radar as is allowed. The front page's maps start without it. A reader can turn it off.

## Requests made, December 5 and 6, 2026

- immm-sfa.github.io: the atlas's page, robots (404) and the two files once each for the check. Then one local run of the collector, which read robots and the two files again with the radar's user agent and its usual pace.
- GitHub, through its API: the repository's file list, its license, its readme and the older data file.
- data.msdlive.org: robots, which answered 502. Nothing more by program. The record page was read once with a web reading tool.
- December 6, 2026, the first hosted run: the two files once, at the radar's usual pace. Both were stored.
