# Texas appraisal districts: appraisal rolls and owner changes

- Source id: `tx_appraisal_districts`
- Pages: the eight districts' own sites, listed in the table below
- Checked: December 1, 2026
- Result: **mixed, by district.** Four post bulk files that a program may fetch. Four do not, or say not to.
- Layer: signal (a change of owner to a new company on a large tract) and context (acreage, owner, land use)

| County | District site | Bulk file | Result | Reason |
|---|---|---|---|---|
| Hood | hoodcad.net | Yes, certified roll once a year | **allowed** | Robots closes only `/wp-admin/`. No terms page. |
| Potter | prad.org | Yes, certified roll once a year, in Google Drive folders | **manual** | Terms allow reuse. The files sit in Google Drive, which a program reaches only through Google's pages or API. |
| Dallas | dallascad.org | Yes, "most current ownership" file, refreshed during the year | **allowed** | Robots closes detail pages, not the files. The GIS page asks users to "update any scripts used for automated downloads". |
| Harris | hcad.org | Yes, refreshed weekly | **allowed** | Robots asks for a 3 second crawl delay. Download host has no robots file. No terms against it. |
| Travis | traviscad.org | Yes, certified and supplemental exports | **allowed** | Robots allows all, with a 10 second crawl delay. Privacy policy silent on automated access. |
| Bexar | bcad.org | No. Exports "available upon request" | **manual** | No posted file. A public information request, with possible fees. |
| Ellis | elliscad.com | Shapefile with ownership, in a Google Drive folder | **manual** | Same Google Drive issue as Potter. |
| Milam | milamad.org | No | **restricted** | The property search page says it "is not intended for the bulk transfer of data". |

## What was verified

All robots files were read with curl and the radar's user agent. Pages built with scripts were read with firecrawl. Each is named below.

- **Hood.** `hoodcad.net/robots.txt` closes only `/wp-admin/`. The Data Downloads page (curl) links a certified roll zip, `2026-CERTIFIED-WEB-FILE-TAXPAYER-COPY.zip`: 18,244,858 bytes, Last-Modified August 26, 2026. It also links current and prior delinquent tax rolls, "updated monthly". The site has no terms page. The footer carries only a copyright line. The site runs on WordPress, built by BIS Consultants. The roll is a Southwest Data Solutions export.
- **Hood file layout.** The server honors byte ranges. Three small ranges were read, under 70 KB in all: the zip directory and two layout files. The zip holds eight comma-delimited tables and a layout file for each: property, building, entity, tax, sale, history and two extras. The property table has the owner name, care-of line, three mailing address lines, situs, legal description, acres, market values and a "confidential" flag. The sale table has the date, deed date, deed volume and page, grantor and instrument. No price.
- **Potter.** `prad.org/robots.txt` answers with the site's script shell, so the host publishes no rules. The Open Records Request page (firecrawl) says its data files "are available free of charge to users for import into other applications". They sit in Google Drive folders. The appraisal folder (firecrawl) lists one folder per certified year, 2021 to 2026, and a "Disclaimer for PRAD Data" PDF. The disclaimer (firecrawl) calls the data a public service, for information only, with no liability. It sets no limit on reuse. `drive.google.com/robots.txt` (curl) allows `/drive/` and `/file` and asks a 1 second crawl delay. The site is built on True Prodigy.
- **Dallas.** `dallascad.org/robots.txt` closes `/Acct` (account detail pages), `/Staff/`, `/Controls/`, `/BizObjects/`, `/Test/` and one form. The Data Products page (curl) lists yearly certified files from 2022, a "2027 Data Files (Most Current Ownership)" file and others. The page says the district gives no technical support. The GIS Data Products page (curl) has a disclaimer on accuracy and asks users to update "scripts used for automated downloads" after a file name changed. No terms page was found.
- **Dallas current file.** `DCAD2027_CURRENT.zip`: 171,503,263 bytes. Its tables are dated November 9, 2026. They include `ACCOUNT_INFO.CSV` (353 MB unpacked), `LAND.CSV`, `MULTI_OWNER.CSV` and a field list. The columns of `ACCOUNT_INFO.CSV` were not read.
- **Harris.** `hcad.org/robots.txt` sets `Crawl-Delay: 3` for every agent and closes nothing. `download.hcad.org/robots.txt` answers 404. The Property Downloads page (firecrawl) shows "Last Updated: November 29, 2026". The Public Data page (curl) says preliminary values are updated weekly from May through August. Files read by header only: `Real_acct_owner.zip` 212,708,220 bytes, `Real_acct_ownership_history.zip` 30,830,561 bytes, `Real_building_land.zip` 234,780,950 bytes. All three Last-Modified November 29, 2026.
- **Harris file layout.** The server honors byte ranges. Five small ranges were read. `Real_acct_ownership_history.zip` holds one table, `ownership_history.txt`, tab-delimited, 125 MB unpacked, with columns `acct`, `purchase_date`, `name`, `site_address`. `Real_acct_owner.zip` holds `deeds.txt` (`acct`, `dos`, `clerk_yr`, `clerk_id`, `deed_id`), `owners.txt` (`acct`, `ln_num`, `name`, `aka`, `pct_own`), `real_acct.txt`, `permits.txt` and three smaller tables.
- **Harris terms.** The Disclaimer page (firecrawl) covers search limits and nightly updates. The Privacy Policy (firecrawl) refers to "our Terms and Conditions". No such page was found. Neither page mentions robots, crawlers or bulk use.
- **Travis.** `traviscad.org/robots.txt` has `Crawl-delay: 10` and `Disallow:` with nothing after it. The Public Information page (curl) lists, under "Publicly Available Data": an export layout, the July 2026 certified export, a supplemental export and JSON versions. Sizes from headers: supplemental export 510,510,679 bytes, Last-Modified November 10, 2026. Supplemental JSON export 3,571,377,528 bytes. The layout zip, 248,399 bytes, was downloaded and read.
- **Travis layout.** It is the True Automation "Legacy 8.0.33" appraisal export. The property record has owner name, owner mailing address, a confidential flag, a confidential name, an address suppression flag, situs, legal description, legal acreage, deed book, page, date and number, and January 1 and current owner fields. The privacy policy (curl) has nothing on automated access.
- **Bexar.** `bcad.org/robots.txt` closes only `/wp-admin/`. Its page sitemap lists no data page. The help center's article on public information requests (firecrawl) lists "GIS geodatabase data, appraisal data, and hearing or protest data exports (available upon request)". Fees may apply.
- **Ellis.** `elliscad.com/robots.txt` answers with the script shell. The GIS Data page (firecrawl) offers a shapefile that "contains ownership, city, esd, parcels & street data", linked to a Google Drive folder. The page has an accuracy disclaimer and no limit on reuse. True Prodigy site.
- **Milam.** `milamad.org/robots.txt` answers with the script shell. The home page and a site map (firecrawl) show no data download. The Property Search Information page (firecrawl) says the data "is considered in the public domain" and that the site "is not intended for the bulk transfer of data". True Prodigy site.

## County clerks' deed records

Not checked for most counties. One check: Dallas County's deed search host, `dallas.tx.publicsearch.us/robots.txt` (curl), allows only the home page and closes everything else. Treat that search as **restricted**. The appraisal files already carry deed dates and deed references, so the clerks' sites are not needed for a first signal.

## A mistake made while checking

The Dallas files are served through `ViewPDFs.aspx`, which ignores byte-range requests. Three requests meant to read under 70 KB each returned the whole 171,503,263 byte file. That broke the 5 MB rule three times. The copies were deleted. Only the zip's directory listing and an old formatting-heavy readme fragment were read from them. Later requests carried a size cap that stops the transfer.

## What it could tell the radar

- **A change of owner on a large tract.** Harris gives a purchase date per account. Hood gives a sale date and deed date. Travis and Dallas give a deed date. A new company name with a recent date on a large rural tract is the signal.
- **Assembly.** Several neighboring accounts moving to the same new company within months.
- **Acreage and land use.** Hood, Travis and Dallas carry acreage. Harris keeps it in the building and land file.
- **Every result ties to a parcel and a county.** The account number links to the district's own map layer.
- **The appraisal roll lags the deed.** A sale shows only after the district processes the deed. How long that takes was not measured.

## Private individuals

- Every file names owners, and most owners are people. Mailing addresses are home addresses.
- Texas lets some owners keep their name off the roll. The Travis and Hood layouts carry a confidential flag. A collector drops any row with that flag.
- **What a collector keeps.** The account number, county, acreage, the date of the last change and a yes or no for "owner changed". It keeps the owner name only when the name carries a business form: LLC, L.L.C., LP, L.P., LTD, INC, CORP, CORPORATION, COMPANY, CO. It does not keep names with TRUST, ESTATE or ET AL, because those are mostly families. Every other name is dropped before the row is stored, and never written to the archive.
- Mailing addresses are never kept, nor are care-of lines, agents or mortgage companies.
- The district's original file is not archived, as with the well reports. Each run stores the extract and the file's address, time, size and hash.

## How a collector would work

For the four allowed districts only.

1. **Harris, weekly.** Ask for `Real_acct_ownership_history.zip` with the last ETag or date. 30.8 MB fits under the 50 MB fetcher limit. Read `ownership_history.txt`, keep rows with a `purchase_date` in the last 180 days and a business-form name, drop every other name.
2. **Dallas, monthly.** 171.5 MB needs a raised size limit for this source, as the well reports have. Stream the zip, read only the account and land tables, apply the same filter.
3. **Travis, when the supplemental export changes.** 510 MB. Stream it. Same filter. Respect the 10 second crawl delay.
4. **Hood, once a year** after certification, plus the monthly delinquent rolls if wanted. 18.2 MB.
5. Keep the robots crawl delays: 3 seconds for Harris, 10 for Travis, at least 5 everywhere.
6. Compare each extract with the last one. A new business owner on a tract of 20 acres or more becomes a candidate. The acreage cut is a guess for the backtest.

## What was not verified

- The columns of the Dallas account file. The district's field list sits inside the file.
- Whether the Hood "TAXPAYER COPY" leaves out confidential owners or only flags them.
- Whether Travis fills every field the layout lists.
- How often Dallas refreshes its "most current ownership" file. Its tables were dated November 9, 2026.
- The Harris terms and conditions the privacy policy names. No page was found.
- How many days pass from a deed to a change in each roll.
- Potter's and Ellis's files themselves, and whether a person could fetch them on a schedule.
- Whether Bexar, Milam or Ellis would send a periodic export on request, and at what fee.
- The other 22 Texas counties' districts. Only these eight were read.
- The clerks' deed searches in seven of the eight counties.

## Requests on December 1, 2026, experiment

Nine requests, for [the land and water experiment](../experiments/2026-12-01-land-and-water.md). Each size was read with a HEAD first. Nothing over 50 MB was downloaded.

- **Harris.** HEAD and GET for `https://download.hcad.org/data/CAMA/2026/Real_acct_ownership_history.zip`, 30,830,561 bytes, 1,628,415 rows. HEAD for `Real_acct_owner.zip`, then one capped 64 KB range of its end. Inside it, `real_acct.txt` is 139,213,891 bytes compressed, so Harris acreage could not be read.
- **Hood.** The Data Downloads page, then HEAD and GET for the certified roll, 18,244,858 bytes, tables dated July 21, 2026. Every confidential flag was blank or `N`.
- **Travis.** The Public Information page, then HEAD for the supplemental export: 510,510,679 bytes. Not downloaded.
- Both downloaded files were deleted after the extract was read. No owner who is a person was written anywhere.
- Found: one data center company's purchase in Harris not yet on the Comptroller's list, and four companies that each bought 300 acres or more in Hood. See the experiment.
