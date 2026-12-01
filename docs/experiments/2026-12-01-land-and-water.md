# Experiment: land and water records as early signals

- Date: December 1, 2026
- Sources: [tx_appraisal_districts](../sources/tx_appraisal_districts.md), [tx_tceq_water_rights](../sources/tx_tceq_water_rights.md), [tx_puc_water_ccn](../sources/tx_puc_water_ccn.md) and [tx_twdb_financial_assistance](../sources/tx_twdb_financial_assistance.md)
- Question: do land sales, water rights, water service areas or water loans show data center activity in the 30 watched Texas counties before the radar's other sources do?
- Method: each source read once, the way its note describes. 38 requests in all, listed at the end. Every request carried the radar's user agent with its contact address. At least 5 seconds passed between requests to one host, 10 for Travis. Sizes were read with a HEAD request before each download. Nothing over 50 MB was downloaded. Files were kept outside the repo and deleted after use. Nothing was stored in a database.

## Short answer

- **Appraisal rolls are the strongest of the four.** Harris's weekly ownership file found one data center company buying land that the Comptroller's list does not yet show: EdgeConnex Operations 5D LLC, July 2026. Hood's yearly roll shows four companies that each bought 300 to 1,170 acres in the year before July 2026. No record says what any of that land is for.
- **Water rights, water service areas and water loans named no data center.** TCEQ's 115 pending applications, 43 PUC water dockets over three months and 6,533 TWDB commitment rows have no data center, cooling or hyperscale wording.
- **The PUC water filings carry a land signal.** A company asking to take a tract out of a water utility's area is a developer moving early. Three such dockets fell in watched counties in three months.
- **Recommendation.** A weekly Harris collector. Add the water filings to the PUC collector, with two terms only. A yearly Hood read. A weekly TCEQ read as context. No TWDB collector for now. Travis is blocked by file size.

## Source 1: Appraisal districts

### What was asked, and when

All times are Central, December 1, 2026.

- **Harris.** 10:56 a.m. HEAD, then GET for `Real_acct_ownership_history.zip`: 30,830,561 bytes, last modified November 29, 2026. 10:57 a.m. HEAD for `Real_acct_owner.zip` (212,708,220 bytes), then one 64 KB byte range of its end, to read the zip's directory. The server honored the range. The request carried a 70,000 byte cap, so a server that ignored the range would have sent nothing.
- **Hood.** 10:58 a.m. The Data Downloads page. 10:59 a.m. HEAD, then GET for `2026-CERTIFIED-WEB-FILE-TAXPAYER-COPY.zip`: 18,244,858 bytes, last modified August 26, 2026. Its tables are dated July 21, 2026.
- **Travis.** 11:00 a.m. The Public Information page, then HEAD for the supplemental export `travis_SUPP 336_2026_WEBSITE EXPORT_Renamed.zip`: 510,510,679 bytes, last modified November 10, 2026. **Not downloaded. It is over 50 MB.**
- Dallas was not read. Its file is 171.5 MB.

### What came back

- **Harris.** One table, 1,628,415 rows: account, purchase date, owner name, site address. 90,164 rows have a purchase date from December 1, 2025 on. 25,379 of those name an owner with a business form. **The file has no acreage.** Acreage sits in `real_acct.txt`, which is 139,213,891 bytes compressed inside `Real_acct_owner.zip`. That is over 50 MB and was not read.
- **Hood.** 69,955 property records, 222,199 sale records. The newest sale is July 23, 2026. 5,499 accounts had a sale from July 1, 2025 to July 21, 2026. Of those, 116 are 20 acres or more, 54 are 50 acres or more and 15 are 100 acres or more. 43 of the 116 have a business owner. The sale table has the date, deed reference and seller. No price.
- **Hood confidential flag.** Every record has the flag blank or `N`. None has `Y`. Whether the "taxpayer copy" leaves confidential owners out or never flags them is still not known.

### What fell in watched counties

Both files cover one watched county each. Every row is in Harris or Hood.

### Rows worth a person's look

None of these records says a data center is planned. Each needs a second record before it is a lead.

**Harris** (look up each account at https://hcad.org/property-search/):

- **EdgeConnex Operations 5D LLC.** Account 1413580010003, 13915 Service Center Dr. Purchase date July 16, 2026. EdgeConnex runs data centers. Its Austin companies are on the Comptroller's list. This one was not on the list saved November 19, 2026. Acreage not read.
- **CenterPoint Energy Houston Electric LLC.** Two accounts with no street number, on Becker Rd and Ranch Country Rd. Purchase date December 18, 2025. CenterPoint is a payer in `config/study_payers.yaml`. Utility land is often a substation. The file does not say.
- **SF HOUH LLC and SF HOUC LLC.** Both on the Comptroller's list. Purchase date August 27, 2024, at 28401 Betka Rd and 15555 Cutten Rd. A check of the match, not a new lead. See lead time below.

**Hood** (look up each account at https://hoodcad.net/; deed references are Hood County clerk instrument numbers):

- **Spectrum Land Holdings LLC.** Nine accounts, 1,165.8 acres, deeds 2026-0000778 and 2026-0000779, January 16, 2026. Largest accounts: R000041676 (490.6 acres) and R000041728 (368.4 acres) on Coates Rd, R000111918 (210.8 acres) on Glen Rose Hwy, R000111793 (51.9 acres) on Pinckard. An assembly of neighboring tracts by one new company.
- **Yellow Viking Devlopment One LLC** (spelled so on the roll). Two accounts, 516.2 acres. R000047160, 514.2 acres on CR 325, deed 2026-0001784, February 11, 2026.
- **Brazos River Property Holdings LLC.** Eight accounts, 466.5 acres on Massey Rd, deed 2025-0010133, July 28, 2025. R000042193 is 256.5 acres.
- **Asparagus Acres LLC.** Three accounts, 356.0 acres on CR 326, deed 2026-0004522, April 8, 2026.
- **Energy Transfer LP.** Three accounts, 139.9 acres on Coke Rd and Colony, deeds 2026-0002855 and 2026-0002856, March 5, 2026. Energy Transfer is a payer in `config/study_payers.yaml`. A pipeline company buying land is most often pipeline work.
- **Pecan Peak Ranch Partners LP.** R000040535, 94.2 acres at 3601 Power Plant Rd, deed 2025-0015371, November 3, 2025. Named here for the road, not the buyer.
- **Brazos Electric Power Cooperative Inc.** R000111146, 12.5 acres on Loop 567, deed 2025-0014648, October 21, 2025. Small. Utility land.

### Lead time against the Comptroller's list

Two Harris owners are on the Comptroller's list, saved November 19, 2026.

- SF HOUH LLC: purchase date August 27, 2024. The list's first effective date for it is July 20, 2024. The roll came **after**.
- SF HOUC LLC: purchase date August 27, 2024. The list's effective date is October 10, 2024. The roll's purchase date came **44 days before**.

Two cases are not a measure. They suggest a purchase date sits within weeks of the Comptroller's date, not months. The days from a deed to the roll's weekly file were not measured. Hood's file is yearly, so a sale shows up 0 to 12 months after the deed. It cannot warn early. It can feed a backtest.

### False-positive patterns

- **Keyword names.** "Energy" in Harris is mostly homebuilders and mineral owners: DRH Energy Inc has 67 accounts bought since December 2025, Newmont Energy Inc 27, most of them house lots. "DC" is often a distribution center or a person's initials. "AI" is often initials. "Oracle" names seven Houston LLCs with a street address in the name, such as Oracle Welch LLC. They read as property holders. Nothing ties them to Oracle Corporation. "Vantage" names a Houston street.
- **January 1 dates.** Harris mineral accounts ("0 IN HARRIS COUNTY") and Hood personal property accounts carry January 1, 2026. They mark a new roll year, not a sale.
- **Ranch buyers.** Most large Hood buyers have ranch or land names. Size alone does not mark a data center.
- **Subdivisions.** Lata Development LLC bought 18 lots and Providence 5 Ranch LLC 11 accounts in Hood. Many small accounts to one buyer is often a subdivision, not an assembly for one site.
- **Short stems.** Stems from the Comptroller's list such as "C1", "SDC", "RPI" and "EDC" matched 20 Harris companies with no visible tie to the listed ones. Only whole names are safe.

### Recommendation

- **Harris, weekly.** A HEAD and, when the ETag changes, one GET of 30.8 MB. Two requests a week. Match whole owner names against the Comptroller's list, `config/entities.yaml`, `config/study_payers.yaml` and the names "data center" and "datacenter". Do not match single words. Keep only business names. To rank by size the collector needs `real_acct.txt`, 139 MB compressed. That needs the owner's word on a raised size limit, or a range read of that one member.
- **Hood, yearly,** two requests after certification. Keep it for the backtest and for assembly by one buyer: 300 acres or more to one company in a year.
- **Travis.** Not possible under the 50 MB rule. 510 MB.
- Dallas and the other districts were not tried.

## Source 2: TCEQ pending water rights applications

### What was asked, and when

- 11:00 a.m. HEAD, then GET for the pending applications page: 272,618 bytes.
- 11:01 to 11:02 a.m. HEAD for nine application PDFs in watched counties. Four were downloaded. Five were not: Hartree Channelview LLC 130,050,769 bytes, Texas Water Utilities LP 77,445,524, MVP Players Inc 71,689,071 and Arete Thomas Ranch Holdings LLC 69,139,723 are over 50 MB. The LCRA package, 30,716,063 bytes, was under the limit and skipped to save load.

### What came back

- **115 rows**, the same count the note found. The newest received date is November 18, 2026.
- **No applicant, county or link on the page holds "data center", "cooling", "hyperscale" or "digital".**
- The page gives no use. Use is in the PDFs. The four read:
  - Targa Downstream LLC, Harris: fire water at its Galena Park marine terminal.
  - CHS Farms Ltd, Bosque: an amendment to an adjudicated right. The letters go to Heidelberg Materials Southwest LLC, a cement and aggregates company.
  - City of Dallas, Collin, Dallas and Denton: to move stored Lake Lewisville water downstream by bed and banks, for municipal and other uses.
  - Whitehead Properties Inc, Tom Green: a scanned PDF with no text. Not read.

### What fell in watched counties

27 rows, as the note found. 25 name a company or public body. Received since January 2025, by an organization:

| Received | County | Applicant | Link |
|---|---|---|---|
| Sept. 14, 2026 | Collin, Dallas, Denton | City of Dallas | [application](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/application/trinity-8-2456g-city-of-dallas.pdf) |
| Sept. 8, 2026 | San Saba | Texas Water Utilities LP (two rows) | [application](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/application/colorado-14-1914a-twu-lp.pdf) |
| July 28, 2026 | Tom Green | Whitehead Properties Inc | [application](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/application/colorado_3262b_whitehead_properties_inc.pdf) |
| June 30, 2026 | Bexar | City of San Antonio (two rows) | [package](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/admin-complete/city-of-san-antonio-19-2161c-adcpackage.pdf) |
| June 22, 2026 | Bexar | Alamo Community College District | [package](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/admin-complete/alamo-ccd-14200-adcpackage.pdf) |
| April 13, 2026 | Bexar | San Antonio Water System | [package](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/admin-complete/saws-5705b-adcpackage.pdf) |
| March 3, 2026 | eight counties incl. Burnet, Matagorda, Travis | Lower Colorado River Authority | [package](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/admin-complete/lcra-5838c-adcpackage.pdf) |
| Feb. 18, 2026 | Bosque, Hill, McLennan | CHS Farms Ltd | [package](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/admin-complete/chs-farms-12-4318h-adcpackage.pdf) |
| Feb. 9, 2026 | Ellis | MVP Players Inc | [package](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/admin-complete/mvp-players-14157-adcpackage.pdf) |
| Oct. 3, 2025 | Harris | Targa Downstream LLC | [package](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/admin-complete/targa-downstream-llc-14148-adcpackage.pdf) |
| June 27, 2025 | Dallas | Trinity River Authority of Texas | page row |
| May 15, 2025 | Harris | Hartree Channelview LLC | [package](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/admin-complete/hartree-channelview-llc-13283-adcpackage.pdf) |
| April 9, 2025 | Burnet | Arete Thomas Ranch Holdings LLC | [package](https://www.tceq.texas.gov/downloads/permitting/water-rights/pending/admin-complete/arete-thomas-ranch-holdings-llc-14120-adcpackage.pdf) |

### Rows worth a person's look

None ties to a data center. The two Harris industrial rows are a marine terminal and a Channelview industrial site. The Whitehead Properties row in Tom Green and the Texas Water Utilities rows in San Saba were not read and could be anything.

### False-positive patterns

- Cities, river authorities and utilities file most rows. Their uses are municipal and regional.
- Company applicants are ranches, quarries and terminals.
- About one row in five names a person.

### How early it might warn

Rarely, and late. A data center that buys water from a utility never shows here. One that seeks its own surface water would, but the application comes after the site is chosen.

### Recommendation

Weekly, one request, as context. Do not expect signals. Do not fetch PDFs on a schedule: four of nine were over 50 MB.

## Source 3: PUC water and sewer CCN cases

### What was asked, and when

- 11:03 a.m. Seven daily filing lists with `UtilityType=W`, November 24 to 30, 2026.
- 11:04 a.m. Five docket searches with `UtilityType=W`, filings from September 1 to November 30, 2026, for "expedited release", "decertif", "certificate of convenience", "data center" and "sale, transfer".

### What came back

- **Daily lists: 154 filings in 106 dockets.** 83 on November 30, 62 on November 24, the rest a holiday week. 110 of the 154 were item type PL. The daily descriptions rarely carry the case style or the county. Only one named an expedited release.
- **Docket searches: 17, 5, 12, 0 and 13 dockets.** 43 dockets in all. **"Data center" found none.** No result ran to a second page.
- **8 of the 43 name a watched county** in the case style's "in ... county" phrase.

### What fell in watched counties

Each docket page is `https://interchange.puc.texas.gov/search/filings/?ControlNumber=` plus the number.

| Docket | County | Petitioner or applicant | Case |
|---|---|---|---|
| [60320](https://interchange.puc.texas.gov/search/filings/?ControlNumber=60320) | Travis | Mustang Ridge LLC | Decertify part of City of Austin's area by streamlined expedited release |
| [59749](https://interchange.puc.texas.gov/search/filings/?ControlNumber=59749) | Travis | Laxmi Manor Developers LLC and Shri Lakshmi Varaaha Estates LLC | Amend Manville WSC's area by streamlined expedited release |
| [60337](https://interchange.puc.texas.gov/search/filings/?ControlNumber=60337) | Wise | Andiron TX 3 LLC | Amend Aqua Texas's area under Water Code § 13.254(a) |
| [59888](https://interchange.puc.texas.gov/search/filings/?ControlNumber=59888) | Hays, Travis | City of Buda | Decertify part of its own area |
| [60309](https://interchange.puc.texas.gov/search/filings/?ControlNumber=60309) | Ellis | Mountain Peak SUD | Amend its certificate |
| [59426](https://interchange.puc.texas.gov/search/filings/?ControlNumber=59426) | Hill, Bosque | CSWR-Texas Utility Operating Company LLC and Hilco United Services | Sale and transfer, dual certification |
| [60475](https://interchange.puc.texas.gov/search/filings/?ControlNumber=60475) | Burnet | CSWR-Texas Utility Operating Company LLC and Windermere Oaks WSC | Sale and transfer |
| [60486](https://interchange.puc.texas.gov/search/filings/?ControlNumber=60486) | Ellis, Hill, Johnson, Somervell, Tarrant | TX CWA Community Water Company and Crest Water Company | Sale and transfer |

### Rows worth a person's look

- **Andiron TX 3 LLC, Wise County.** A company asking to leave Aqua Texas's area. The petition will hold a map and acreage. Not read.
- **Mustang Ridge LLC, Travis County.** A company asking to leave City of Austin's water area by expedited release.
- Laxmi Manor Developers LLC reads as a housing developer.

### False-positive patterns

- **Housing.** Most expedited release petitioners statewide are homebuilders and land funds: Continental Homes of Texas, Castlerock Communities, Hockley Estates II.
- **Utility roll-ups.** "Sale, transfer" is mostly CSWR-Texas and other buyers of small water systems. Context, not a land signal.
- **"Certificate of convenience"** brings utilities amending their own areas. Routine.
- **County words.** "Hill" matched Rose Hill SUD and Springs Hill SUD. "Austin" matched City of Austin. "Milam" and "Falls" matched Bell-Milam-Falls WSC, a Williamson County case. Match only the "in ... county" phrase.

### How early it might warn

This is the earliest of the water records. A developer files for release once it controls the land and before it builds. The filings hold maps and acreage. A data center developer would file here only if it wants out of a small utility's area. No petition in three months said who the end user was.

### Recommendation

Add to `collectors/tx/puc_interchange.py`. Seven more daily lists a run with `UtilityType=W`. Search dockets for "expedited release" and "decertif" only. Measured volume: 22 dockets in three months statewide, 4 of them in a watched county, about one every three weeks. That is at most one docket search a day for each term, often none. Make a signal only from the "in ... county" phrase and a business petitioner. Leave out "certificate of convenience" and "sale, transfer".

## Source 4: TWDB financial assistance

### What was asked, and when

- 11:05 a.m. HEAD, then GET for `Financial-Assistance-Project-Details-dashboard-data.xlsx`: 1,244,876 bytes, last modified October 8, 2026, the same file the note found.

### What came back

- **Three sheets, not one.** "Project Details" has **6,533 rows**, not the 491 the note's web tool reported. Commitment dates run from August 22, 1958 to September 10, 2026. "Payments Details" has 3,492 rows. "Disbursement Details" has 6,401.
- No county column. The entity is a name such as "Granbury" or "Parker County SUD".
- 428 rows and 256 projects have a commitment date from January 2025 on.
- **No project name in all 6,533 rows holds "data center", "industrial", "hyperscale" or "cooling".**

### What fell in watched counties

Entities were placed in counties by matching the radar's place list (`config/tx_places.csv`) and county names. 68 projects since 2025 matched. About ten are false matches, below. Water supply projects among them:

- Granbury North WTP Improvements, project 63119, $49,985,000 DWSRF, September 10, 2026. Hood.
- Parker County SUD Water Treatment Plant Expansion, project 63032, $37,642,456 DWSRF, August 6, 2026. Parker.
- Mineral Wells Hilltop WTP and Brazos Pump Station Expansion, project 63085, $58,780,000 DWSRF, December 16, 2025. Mineral Wells lies mostly in Palo Pinto.
- Fort Worth Eagle Mountain WTP 35 MGD Expansion, project 51092, $180,000,000 WDF, July 24, 2025. Serves the Wise and Parker side of Fort Worth.
- Abilene 2024 Northeast WTP Improvements, project 63094, $49,000,000 DWSRF, December 16, 2025. Taylor.
- Pflugerville Secondary Colorado River Raw Water Line, project 63075, $74,775,000 DWSRF, August 21, 2025. Travis.
- Bay City North Water Treatment Plant and Transmission, project 21915, $15,000,000, February 19, 2026. Matagorda.
- Shallowater Water and Wastewater Improvements, project 21867, $8,400,000 WDF, May 8, 2025. Lubbock.

The project page is https://www.twdb.texas.gov/newsmedia/funding_commitments/project_details.asp.

### Rows worth a person's look

Granbury and Parker County SUD, because Hood and Parker carry other land signals. Nothing in the file says why either plant is growing.

### False-positive patterns

- **Place names.** "Cameron" placed eight Cameron County projects in Milam, where the city of Cameron is. "Taylor Lake Village" placed a Harris project in Taylor.
- **Big cities.** Fort Worth, Houston and Austin span several counties and borrow for their whole systems.
- **Flood and lead pipe programs.** About a third of the matches are flood control or lead service line work.

### How early it might warn

Late. A commitment follows a plan, often a year or more after the first local signs. The file does not name a customer.

### Recommendation

No collector now. If wanted later, a HEAD once a month, one GET when it changes and an entity-to-county table built by hand. Score it as context only.

## What could not be verified

- What any of the named Hood or Harris buyers plan for their land.
- Acreage for any Harris account. The file that holds it is over 50 MB.
- How many days pass from a deed to the Harris weekly file.
- Whether Hood's taxpayer copy leaves confidential owners out.
- Travis, Dallas and the other districts.
- The use and amount in five TCEQ applications. Four PDFs were over 50 MB. One was a scan with no text.
- The maps and acreage in the PUC petitions. No filing was opened.
- Whether `UtilityType=W` covers sewer cases. The search form's choices were not read.
- Why any TWDB project is growing. The yearly intended use plans were not read.

## Every request made

All on December 1, 2026. Times are UTC, from the experiment's log. Size is bytes received.

| Time | Method | Status | Bytes | URL |
|---|---|---|---|---|
| 16:56:12 | HEAD | 200 | 0 | https://download.hcad.org/data/CAMA/2026/Real_acct_ownership_history.zip |
| 16:56:37 | GET | 200 | 30,830,561 | https://download.hcad.org/data/CAMA/2026/Real_acct_ownership_history.zip |
| 16:57:29 | HEAD | 200 | 0 | https://download.hcad.org/data/CAMA/2026/Real_acct_owner.zip |
| 16:57:40 | GET range | 206 | 65,536 | https://download.hcad.org/data/CAMA/2026/Real_acct_owner.zip |
| 16:58:55 | GET | 200 | 137,834 | https://hoodcad.net/data-downloads/ |
| 16:59:02 | HEAD | 200 | 0 | https://hoodcad.net/wp-content/uploads/2026/08/2026-CERTIFIED-WEB-FILE-TAXPAYER-COPY.zip |
| 16:59:08 | GET | 200 | 18,244,858 | https://hoodcad.net/wp-content/uploads/2026/08/2026-CERTIFIED-WEB-FILE-TAXPAYER-COPY.zip |
| 17:00:11 | GET | 200 | 129,407 | https://traviscad.org/publicinformation/ |
| 17:00:28 | HEAD | 200 | 0 | https://traviscad.org/wp-content/largefiles/travis_SUPP%20336_2026_WEBSITE%20EXPORT_Renamed.zip |
| 17:00:35 | HEAD | 200 | 0 | https://www.tceq.texas.gov/permitting/water_rights/wr-permitting/view-wr-pend-apps |
| 17:00:41 | GET | 200 | 272,618 | https://www.tceq.texas.gov/permitting/water_rights/wr-permitting/view-wr-pend-apps |
| 17:01:23 | HEAD | 200 | 0 | …/pending/admin-complete/targa-downstream-llc-14148-adcpackage.pdf |
| 17:01:28 | GET | 200 | 6,100,626 | …/pending/admin-complete/targa-downstream-llc-14148-adcpackage.pdf |
| 17:01:34 | HEAD | 200 | 0 | …/pending/admin-complete/hartree-channelview-llc-13283-adcpackage.pdf |
| 17:01:39 | HEAD | 200 | 0 | …/pending/admin-complete/chs-farms-12-4318h-adcpackage.pdf |
| 17:01:44 | GET | 200 | 15,234,122 | …/pending/admin-complete/chs-farms-12-4318h-adcpackage.pdf |
| 17:01:49 | HEAD | 200 | 0 | …/pending/application/colorado-14-1914a-twu-lp.pdf |
| 17:01:54 | HEAD | 200 | 0 | …/pending/application/colorado_3262b_whitehead_properties_inc.pdf |
| 17:02:00 | GET | 200 | 13,217,467 | …/pending/application/colorado_3262b_whitehead_properties_inc.pdf |
| 17:02:05 | HEAD | 200 | 0 | …/pending/admin-complete/arete-thomas-ranch-holdings-llc-14120-adcpackage.pdf |
| 17:02:10 | HEAD | 200 | 0 | …/pending/admin-complete/mvp-players-14157-adcpackage.pdf |
| 17:02:15 | HEAD | 200 | 0 | …/pending/application/trinity-8-2456g-city-of-dallas.pdf |
| 17:02:21 | GET | 200 | 17,332,542 | …/pending/application/trinity-8-2456g-city-of-dallas.pdf |
| 17:02:26 | HEAD | 200 | 0 | …/pending/admin-complete/lcra-5838c-adcpackage.pdf |
| 17:03:17 | GET | 200 | 62,561 | https://interchange.puc.texas.gov/search/dailyfilings/?DateFiledFrom=2026-11-24&DateFiledTo=2026-11-24&UtilityType=W |
| 17:03:22 | GET | 200 | 19,277 | same, 2026-11-25 |
| 17:03:27 | GET | 200 | 13,923 | same, 2026-11-26 |
| 17:03:34 | GET | 200 | 15,463 | same, 2026-11-27 |
| 17:03:40 | GET | 200 | 13,923 | same, 2026-11-28 |
| 17:03:45 | GET | 200 | 16,276 | same, 2026-11-29 |
| 17:03:51 | GET | 200 | 78,360 | same, 2026-11-30 |
| 17:04:24 | GET | 200 | 29,711 | https://interchange.puc.texas.gov/search/dockets/?UtilityType=W&ItemMatch=0&DateFiledFrom=09%2F01%2F2026%2000%3A00%3A00&DateFiledTo=11%2F30%2F2026%2000%3A00%3A00&FilingDescription=expedited+release&SortOrder=Ascending |
| 17:04:30 | GET | 200 | 19,065 | same, `FilingDescription=decertif` |
| 17:04:35 | GET | 200 | 25,278 | same, `FilingDescription=certificate+of+convenience` |
| 17:04:40 | GET | 200 | 11,073 | same, `FilingDescription=data+center` |
| 17:04:45 | GET | 200 | 26,287 | same, `FilingDescription=sale%2C+transfer` |
| 17:05:13 | HEAD | 200 | 0 | https://www.twdb.texas.gov/newsmedia/funding_commitments/doc/Financial-Assistance-Project-Details-dashboard-data.xlsx |
| 17:05:18 | GET | 200 | 1,244,876 | https://www.twdb.texas.gov/newsmedia/funding_commitments/doc/Financial-Assistance-Project-Details-dashboard-data.xlsx |

The TCEQ PDF addresses start with `https://www.tceq.texas.gov/downloads/permitting/water-rights`.

No request answered 403, 429, a captcha or a login. No robots file was read again: each note records its host's rules. Every downloaded file was deleted after it was read. SHA-256 of the two appraisal files: Harris `929f619772f07f81870cd977e29d0335590e6a7c6f963a6c05f9a975c8022156`, Hood `5a5fe0bb64613e2a5c9124fdaf68039b5ef4c68b282cdcaa0ccb867bfad44018`.
