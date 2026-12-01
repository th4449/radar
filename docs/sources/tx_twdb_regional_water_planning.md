# TWDB regional water planning

- Source id: `tx_twdb_regional_water_planning`
- Page: https://www.twdb.texas.gov/waterplanning/rwp/index.asp
- Checked: December 1, 2026
- Result: **allowed.** Same host and policies as the well reports: robots closes only `/calendar/` and the board freely grants permission to copy.
- Layer: context (projected water demand and planned supply by region and county, on a five-year cycle)

## What was verified

- **Robots and terms.** Not read again. See [tx_twdb_well_reports.md](tx_twdb_well_reports.md).
- **The planning index** (curl, one request) links: the planning group meeting schedule, the seventh cycle (2031 regional plans), the 2026 regional plans and earlier ones, the rules, and planning data: the regional water planning database, a planning data dashboard, population and water demand projections and the water use survey.
- **The seventh cycle page** (curl, one request) says documents for the 2031 plans are posted there and "will be updated through the planning cycle".
- **The meeting schedule** is on another host, `calendar.twdb.texas.gov`. Its robots file answers 404 (curl), so it publishes no rules. The `/calendar/` rule on the main host does not reach it.
- No page read names a data center.

## What it could tell the radar

- **Context, not early warning.** Regional plans set demand by county and water use category for decades ahead. A large new demand may appear as a revised projection or a new project in a plan amendment.
- **Planning group agendas** may carry requests to revise demand projections for a county. That would be the earliest point here. The agendas were not read.
- Ties to a region and a county, not to a parcel.

## How a collector would work

Not a first priority. If built:

1. Once a month, read the meeting schedule and fetch agendas for the regions that hold the 30 counties.
2. Search agenda text for "data center", "large load", "demand projection revision" and county names.
3. Once a cycle, load the demand projections for the 30 counties as context.

## What was not verified

- The meeting schedule's layout and whether agendas are posted on it or on each region's own site.
- Which planning regions hold the 30 counties.
- Whether the 2031 cycle's demand revision requests name customers.
- The regional water planning database and its download format.
