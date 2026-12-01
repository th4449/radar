# Texas Bond Review Board local debt data

- Source id: `tx_bond_review_board_debt`
- Pages: https://www.brb.texas.gov/local-government-services/ and the board's datasets on the state open data portal, https://data.texas.gov/stories/s/Texas-Bond-Review-Board-Datasets/3wup-mcbk
- Checked: December 1, 2026
- Result: **allowed.** The robots files of all three hosts leave the pages and data open, no page states terms against automated access and the datasets are marked public domain.
- Layer: signal for local bond elections. Context for debt outstanding and issuance fees.

## What was verified

- **Robots rules, the board's site.** `https://www.brb.texas.gov/robots.txt` closes only `/wp-admin/` and sets `Crawl-delay: 10`. Every request to this host was spaced at least 10 seconds apart.
- **Robots rules, the board's data site.** `https://data.brb.texas.gov/robots.txt` closes only `/css/`, `/img/` and `/js/`.
- **Robots rules, the open data portal.** `https://data.texas.gov/robots.txt` sets `Crawl-delay: 1`. It closes search and browse pages, OData and a few other paths. It does not close `/api/views/` or `/resource/`, which the radar would use.
- **Terms.** The board's site has no terms of use page. Its privacy policy and its disclaimer, both read in full, say nothing about robots, crawlers or scraping. The privacy policy says server logs record the user agent and that attempts to upload or change content are prohibited. The disclaimer says the data "has not been independently verified" and can differ substantially from actual debt.
- **License.** All three local datasets carry the license "Public Domain" and the attribution "Texas Bond Review Board" in the portal's metadata.
- **The Comptroller's local debt page now belongs to the board.** `https://comptroller.texas.gov/transparency/local/debt/` redirects to `https://data.brb.texas.gov/local/`. The Comptroller's robots file allows `/transparency/`. No separate Comptroller source is needed.
- **The board does not approve local debt.** Its page says so. It compiles what the Attorney General's Public Finance Division and the Comptroller report to it.

## The datasets

Read from the portal's metadata and from small queries on December 1, 2026.

| Dataset | Portal id | Rows | Newest record | Rows last updated | County field |
|---|---|---|---|---|---|
| Local Debt Bond Election Results | `kbmc-qmvg` | 10,828 | election of November 3, 2026 | November 24, 2026 | yes |
| Debt Outstanding By Issuance Local By Year | `3qmf-seku` | 153,445 | fiscal year 2025 | September 10, 2026 | yes |
| Local Issuance Fee By Year | `9gzb-2s7j` | 221,213 | closing of August 28, 2025 | October 6, 2026 | no |

- **All three say "Update Frequency: Daily".** Only the election data behaves that way. The other two hold a fiscal year that ended August 31, 2025.
- **Election rows.** Issuer, issuer type, county, election date, proposition number, amount, purpose, purpose description, votes for and against, result and estimated debt service. Results of the November 3, 2026 election were in the data three weeks later.
- **County is joined text.** A district in two counties reads `Milam-Williamson`. A school district in three reads `Falls-Milam-Bell`. The field had 310 distinct values. Splitting on the hyphen gives county names. No Texas county name has a hyphen.
- **Outstanding debt rows.** One row per issue per fiscal year: issuer, type, county, issue name, purpose, closing date, pledge, principal and interest outstanding, tax rates, taxable value and population. **It excludes conduit debt**, so industrial development corporation bonds are not in it.
- **Fee rows.** One row per fee per issue. Issuer, issue name, par, new money par, closing date, purpose, sale type and the firms paid. No county. It can be joined to the outstanding data by government name.
- **The board's own search page,** `https://brb.texas.gov/searchable-db.html`, is a script that reads these same portal datasets. It needs no login.

## What it could tell the radar

- **Water district and special district bond elections.** A new municipal utility district or water control district asks its voters to authorize bonds for water, sewer, drainage and roads. A large campus on raw land needs exactly that. The election is public before the debt is sold and often before construction.
- **What one looks like.** A query for Milam and Hood counties returned Sandow MUD 1, 1A and 1C in Milam and Williamson counties. On November 4, 2025, voters there authorized $4.03 billion for 1A and $6.18 billion for 1C, counting refunding authority. Whether these districts serve a data center was not checked.
- **Large elections are common.** Since January 2025, 25 elections each authorized at least $2.29 billion for one issuer, counting every proposition on the ballot. Most were municipal utility districts in growing suburban counties: Collin, Denton, Fort Bend, Grayson and Rockwall. Two watched counties were on the list: Prairie Ridge MMD 1B in Ellis, $3.54 billion, and Johnson County MUD 1 in Johnson, $3.31 billion, both on May 2, 2026. What any of them serves was not checked. Size alone does not mark a data center. A lead needs a second record, such as an agenda, a TCEQ filing or a district's creation order.
- **County and city bonds for roads and water.** A county road bond can follow a large project. It is a weak signal by itself.
- **Context.** Debt outstanding and tax rates per district give a baseline for each watched county.
- **What it cannot show.** The company behind a district. Debt that is not a public security, such as a developer's bank loan. Conduit bonds in the outstanding data. Any issue sold since August 2025 in the fee and outstanding data.

## Private activity bond program

The board also runs the state's private activity bond allocation. Its 2026 program page links a weekly status workbook, `2026PABSUMMARY11.13.2026.xlsx`, last updated November 13, 2026.

- It was read once with a web reading tool (firecrawl), not with the radar's fetcher. The workbook was not downloaded.
- Its sheets list each reservation with issuer, project, location, requested and reserved amounts and dates. Location is a city.
- The tool's summary named industrial projects in the "SC5 OTHER" sheet, such as a solid waste facility and feedlots, and one water furnishing project from 2024. No row named a data center. The rows were not checked by hand.
- Data centers are not an exempt facility category under federal tax law, so a campus itself should not appear. Water, sewage, solid waste and local electric facilities can.

## How a collector would work

1. Once a week, ask the portal for election rows in `kbmc-qmvg` with an election date after the last one seen. One request, filtered with `$where` on election date. Use the radar's user agent and keep one second between requests.
2. Split the county field on the hyphen and keep rows that touch a watched county.
3. Keep every row. Mark water districts, other special districts and county road or water propositions for review.
4. Once a year, after the board posts a new fiscal year, read `3qmf-seku` and `9gzb-2s7j` for the watched counties to refresh the baseline.
5. Store the query and the answer with their hash, like any document. If the column list changes, stop and wait for a person.

## What was not verified

- What the `source` column in the election data holds.
- Whether an election appears in the data before the canvass or only after.
- Whether two Denton County rows with the same total on two election dates are a repeat election or a duplicate.
- Whether any Sandow district is tied to a data center.
- The bond election database the board's page links. It is the same search page, so it was not opened twice.
- The private activity bond workbook row by row.
- A request from GitHub's servers. All requests came from a desk.

## Requests made

All with the radar's user agent on December 1, 2026: nine to `www.brb.texas.gov`, one to `brb.texas.gov`, two to `data.brb.texas.gov`, ten to `data.texas.gov` and two to `comptroller.texas.gov`. The web reading tool read the workbook once.

## Requests on December 1, 2026, experiment

Made for [the debt and business filings experiment](../experiments/2026-12-01-debt-and-business-filings.md), with the radar's user agent. Times are UTC. All answered 200. None was refused, challenged or rate limited.

- 16:56:21, `data.texas.gov`: metadata for `kbmc-qmvg`.
- 16:56:41, `data.texas.gov`: election rows since January 1, 2024 with a watched county name in the county text. 587 rows.
- 16:57:41, `data.texas.gov`: non-school election rows statewide since January 1, 2023 with a data center, industrial, power or economic development term. 9 rows, all economic development.
- 16:58:02, `data.texas.gov`: first election date for each water district in a watched county. 357 districts.
- 16:58:12 to 16:59:04, `www.brb.texas.gov`, 10 seconds apart: robots file, sitemap, page sitemap, 2026 program year page, one HEAD (180,525 bytes) and one GET for `2026PABSUMMARY12.01.2026.xlsx`.
- 16:59:26, `data.texas.gov`: one row of `3qmf-seku`.
- 16:59:39, `data.texas.gov`: fiscal year 2025 issues in watched counties that closed on or after September 1, 2024. 497 rows.

Two facts learned for the collector: the county text is joined with hyphens, commas and an ampersand, so split on all three. Election rows appear before their results are filled in.
