# TxGIO statewide land parcels

- Source id: `tx_parcels`
- Pages: https://www.geographic.texas.gov/stratmap/land-parcels.html and the DataHub at https://data.geographic.texas.gov/
- Checked: December 1, 2026
- Result: **manual.** The DataHub's host refused the radar's plain request with a 403.
- Layer: context (parcel shapes in one schema for all counties, a year or more behind)

## What was verified

- **The program page** (curl). TxGIO, a division of the Texas Water Development Board, takes parcel layers from appraisal districts or their vendors and translates them into one statewide schema. The page says there is never a final version, because each county updates on its own schedule. It points to the DataHub to download.
- **What the parcels hold**, as the page says: boundaries with owner, land use, value and location attributes, in shapefile and geodatabase form. Attributes come "as-is" from the districts.
- **Robots.** `www.geographic.texas.gov/robots.txt` answers 404, so that host publishes no rules.
- **The DataHub refused.** `data.geographic.texas.gov/robots.txt` answered 403, "Request blocked", from CloudFront, to the radar's user agent. No other request was sent to that host and no other way in was tried.
- **Terms.** The site policies page carries only a copyright line in its readable text. The parent agency's policies, read for the well reports, say the board "freely grants permission to copy and distribute its materials". See [tx_twdb_well_reports.md](tx_twdb_well_reports.md).

## What it could tell the radar

- A base layer: parcel shapes and acreage for all 30 counties in one schema, to place a signal on a tract.
- It is not a signal source. Each county's data is as old as the district's last delivery.

## Private individuals

The layer carries owner names as the districts send them. A person who loads it keeps only shapes, account numbers and acreage, and drops owner names, as in [tx_appraisal_districts.md](tx_appraisal_districts.md).

## What was not verified

- Which year each of the 30 counties is on.
- File sizes on the DataHub.
- Whether the DataHub blocks every program or only some user agents. The block was taken as a refusal.
- Whether TxGIO offers an API or bulk access on request. A person could ask.
