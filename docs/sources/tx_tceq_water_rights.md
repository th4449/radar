# TCEQ pending water rights applications

- Source id: `tx_tceq_water_rights`
- Page: https://www.tceq.texas.gov/permitting/water_rights/wr-permitting/view-wr-pend-apps
- Checked: December 1, 2026
- Result: **allowed.** Same host and policies as the legacy air lists. The robots file leaves `/permitting/` and `/downloads/` open.
- Layer: signal (a new application to divert surface water, by county)

## What was verified

- **Robots.** `www.tceq.texas.gov/robots.txt` read again with curl on December 1, 2026. For every agent it closes the site search, two named pages and `/portal_vocabularies`. It does not close `/permitting/` or `/downloads/`, where the application files sit. A Googlebot block closes paths ending in `view`, which would cover this page's address, `view-wr-pend-apps`. It applies to Googlebot only.
- **Terms.** Not read again. The policies call site content public domain unless noted and ask for acknowledgment. See [tx_tceq_air_pending_legacy.md](tx_tceq_air_pending_legacy.md).
- **The page** (curl, one request). One table per river basin. Columns: applicant, water right number, county, received by TCEQ, administratively complete, notice issued and public meeting. Each date links a PDF: the application, the file at administrative completeness, the notice package with draft permit and technical memos, or the meeting notice.
- **115 rows** on December 1, 2026. Received dates run from 2011 to October 2026.
- **27 rows name one of the 30 counties**: Bexar, Bosque and Hill, Bowie, Burnet, Matagorda and Travis (one regional row), Dallas, Ellis, Harris, San Saba and Tom Green.
- **No applicant name holds "data center"** or a like word.
- **Final actions** are in a separate spreadsheet, `final-actionsfy25.xlsx`. Issued permits are in the Chief Clerk's Commissioners' Integrated Database.
- The page explains which applications need notice, under 30 TAC Chapter 295, Subchapter C.

## What it could tell the radar

- A new or amended surface water right in a test county, with a received date. A data center that brings its own surface supply would show here. One that buys from a utility would not.
- It ties to a county, sometimes several. It does not give a parcel. The application PDF gives the diversion point.
- It is a slow, small list. Expect few signals.

## Private individuals

About one row in five names a person, not a company or public body. Four of the 27 rows in the test counties did. The page is stored restricted. A row becomes a signal only when its applicant shows a business form or a public body, as with the air lists.

## How a collector would work

1. Once a week, ask for the page with its ETag. One request.
2. Parse each basin's table. If a column or table changes, stop with a layout error.
3. Compare rows with the last copy. A new row, or a new date in a row, is an event.
4. Keep the PDF link. Fetch a PDF only for a row that became a signal, as with air applications.
5. Credit TCEQ.

## What was not verified

- How often the page changes.
- Whether rows leave the page on issuance, withdrawal or both.
- The Commissioners' Integrated Database and its terms.
- TCEQ's water rights database downloads and the Water Rights Viewer.
- Groundwater. Texas regulates it through groundwater conservation districts, not TCEQ. None was checked. The board's well reports are covered in [tx_twdb_well_reports.md](tx_twdb_well_reports.md).

## Requests on December 1, 2026, experiment

Fourteen requests, for [the land and water experiment](../experiments/2026-12-01-land-and-water.md).

- HEAD and GET for the page: 272,618 bytes, 115 rows, 27 in watched counties. No row names a data center or cooling.
- HEAD for nine application PDFs in watched counties. Four were downloaded and read, 6.1 to 17.3 MB each. Four were over 50 MB and not fetched: Hartree Channelview, Texas Water Utilities, MVP Players and Arete Thomas Ranch Holdings. LCRA's, 30.7 MB, was skipped.
- The PDFs were deleted after reading.
