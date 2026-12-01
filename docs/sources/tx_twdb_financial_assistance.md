# TWDB financial assistance commitments

- Source id: `tx_twdb_financial_assistance`
- Page: https://www.twdb.texas.gov/newsmedia/funding_commitments/project_details.asp
- Checked: December 1, 2026
- Result: **allowed.** The robots file closes only the calendar and the site policies grant permission to copy. It is a late, thin signal.
- Layer: context. Loans and grants to water utilities, by entity and project.

## What was verified

- **Robots rules.** `https://www.twdb.texas.gov/robots.txt` closes only `/calendar/`, the same as on November 20, 2026. No crawl delay.
- **Terms.** The board's site policies grant permission to copy and distribute its materials. Read for [tx_twdb_well_reports.md](tx_twdb_well_reports.md) on November 20, 2026 and not read again.
- **The file.** The project details page links `/newsmedia/funding_commitments/doc/Financial-Assistance-Project-Details-dashboard-data.xlsx`. Its headers, asked for once, gave 1,244,876 bytes, last modified October 8, 2026. It was not downloaded.
- **Its layout,** read once with a web reading tool (firecrawl): one sheet, "Project Details", with lead project authority, project number, project name, project status, responsible authority, commitment code, net commitment amount, commitment status, program, amount committed, commitment date and closing date. About 491 rows. Commitment dates ran from January 10, 2025 to September 10, 2026. Programs: DWSRF, CWSRF, SWIFT, WDF, EDAP, FIF, AGRIC and GRG. The tool said the file was too long to read in full, so these figures cover only the part it read.
- **No county column was confirmed.** The tool called "Lead Project Authority" a county column. The name says it is an entity.
- **The "Applications Received" page,** `/board/applications.asp`, was read once. It held 52 entries, all agricultural water conservation grant requests received from March 2024 to March 2025. It is not a list of loan applications.

## What it could tell the radar

- **Water supply financing for a utility near a site.** A water supply corporation or city that borrows to expand a plant or add wells may be preparing for a large new customer.
- **What it cannot show.** The customer. Project names describe the work, not who it is for. Commitments come after a project is planned, often a year or more after the first local signs.

## How a collector would work

1. Once a month, ask for the file's headers. If the date or ETag changed, fetch it once with the radar's user agent.
2. Keep the file and its hash. Extract rows whose entity is in a watched county, using a list of entities by county that the radar does not yet have.

## What was not verified

- The file's full contents. The tool read only part of it.
- How often the board replaces the file.
- The board's State Revolving Fund intended use plans, which list each requested project with a description. They are yearly PDFs. One showed up in search results and was not opened.
- Whether any commitment in a watched county is tied to a data center.

## Requests on December 1, 2026, experiment

Two requests, for [the land and water experiment](../experiments/2026-12-01-land-and-water.md).

- HEAD and GET for the workbook: 1,244,876 bytes, last modified October 8, 2026.
- It has three sheets. "Project Details" holds 6,533 rows, not about 491, from 1958 to September 10, 2026. "Payments Details" holds 3,492 and "Disbursement Details" 6,401.
- No county column, as the note said. No project name holds "data center", "industrial", "hyperscale" or "cooling".
