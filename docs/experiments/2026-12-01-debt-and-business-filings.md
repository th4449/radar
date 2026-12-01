# Experiment: debt and business filings as early signals

- Date: December 1, 2026
- Sources: [tx_bond_review_board_debt](../sources/tx_bond_review_board_debt.md) and [tx_active_franchise_taxpayers](../sources/tx_active_franchise_taxpayers.md)
- Question: does either source name data center activity in the 30 watched Texas counties before the radar's other sources do?
- Method: each source read once, the way its note describes. 16 requests in all, listed at the end. Every request carried the radar's user agent with its contact address. Files were kept outside the repo. Nothing was stored in a database.

## Short answer

- **Bond elections do not name data centers.** No proposition statewide since January 2023 uses the words data center, industrial, electric, power, energy, large load or computing. The useful signal is indirect: a new water district on raw land, with one to four voters, authorizing a very large sum. That fits a data center campus and fits a subdivision just as well. It is context, not a lead.
- **The franchise taxpayer file does name companies, and some of them name a place.** It turned up 128 new companies since January 2026 with a strong data center word in the name. Ten of them name a town or county in the watch list. The best of those were already on the Comptroller's registered data center list, which the radar reads now.
- **Lead time is real but rare.** For 29 owners on the Comptroller's list, the franchise file had the company a median of 105 days before the list's effective date. Only 4 of the 29 had "data center" in the name, so a name filter would have caught only those 4.
- **Recommendation.** Build a small weekly collector for the franchise file. Build a cheaper bond election reader as a context layer and do not score it. Do not collect the private activity bond workbook.

## Source 1: Bond Review Board local debt

### What was asked and when

All times are Central, December 1, 2026.

- 10:56 a.m. Metadata for the election dataset `kbmc-qmvg`. Rows last updated November 24, 2026. The newest election date is November 3, 2026.
- 10:56 a.m. Every election row since January 1, 2024 whose county text contains one of the 30 county names. **587 rows.**
- 10:57 a.m. Every non-school election row statewide since January 1, 2023 whose issuer name, purpose or description contains data, industrial, large load, electric, power, energy, economic development, technology park, business park or computing. **9 rows.** All nine are "economic development."
- 10:58 a.m. For every water district that has touched a watched county, its first election in the data. **357 districts.**
- 10:58 to 10:59 a.m. The board's robots file, sitemap, page sitemap, 2026 program year page, then one HEAD and one GET for the private activity bond workbook `2026PABSUMMARY12.01.2026.xlsx`. The HEAD reported 180,525 bytes, last modified December 1, 2026 at 8:21 a.m. Central. The workbook was newer than the one the note read.
- 10:59 a.m. One row of the outstanding debt dataset `3qmf-seku`, to learn its fields. Then every issue that closed between September 1, 2024 and August 31, 2025 in a watched county. **497 rows.**

### What fell in watched counties

- **Elections since 2024: 581 rows** after splitting the county text. 305 water district rows, 177 school, 83 city, 6 county, 1 college. 112 water district elections.
- **76 of the 112 water district elections had 10 or fewer votes.** Most had one or two. These are districts on land with almost no residents, where the developer's people are the voters.
- **81 water districts held their first election in the data since 2024.** Harris 36, Travis 20, Ellis 7, Johnson 5, Bexar 3, Milam 3, Burnet 3, Wise 2, Austin 1, Dallas 1, Parker 1.
- **The election rows arrive before the results.** Of 89 rows for November 3, 2026, 33 had no votes and 56 had votes but no result. No row had a future election date, so the data does not show an election before it happens.
- **Purpose text is thin.** 300 rows say only "Other." Where a description exists it reads "Water, Sewer & Drainage," "Roads," "Recreational Facilities," "Economic Development" or "Parking." No row names a customer.
- **Outstanding debt, fiscal year 2025:** 200 water district issues, 172 city, 106 school, 9 county. The rural ones are small city water bonds and a few new districts selling their first bonds. It ends August 31, 2025.
- **Private activity bonds:** no row names a data center. The only watched-county row outside housing is a feedlot in Dublin, Erath County. The workbook adds nothing for the radar.

### Rows worth a person's look

Size alone does not mark a data center. Each of these needs a second record before it is a lead. None was checked against a district's creation order or agenda.

| Issuer | County | Election | Authorized | Votes | Why look | Query |
|---|---|---|---|---|---|---|
| Sandow MUD 1A and 1C | Milam, Williamson | Nov 4, 2025 | $4.03B and $6.18B, counting refunding | 1 and 2 | First elections. Largest rural authorizations in the set. The Comptroller's list has a "Milam County Data Center," owner MDC Building 1, LLC, occupant Orion DC I, LLC. Whether it lies inside a Sandow district was not checked. | [1A](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Sandow%20MUD%201A), [1C](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Sandow%20MUD%201C), [1](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Sandow%20MUD%201) |
| Austin County MMD 1 | Austin | Nov 5, 2024 | $1.55B, of which $121.5M economic development | 4 | A ranked county. Economic development bonds let a district pay incentives to a business. | [query](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Austin%20County%20MMD%201) |
| 290 Betka MMD 1 | Harris | May 2, 2026 | $1.04B, with $120M economic development and $217.5M parking | 1 | First election. Parking and economic development are unusual for a housing district. | [query](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=290%20Betka%20MMD%201) |
| Johnson County MUD 1 | Johnson | May 2, 2026 | $3.31B | 1 | First election. | [query](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Johnson%20County%20MUD%201) |
| North Johnson County MMD 1 | Johnson | Nov 4, 2025, then May 2, 2026 | $1.11B | 2 for, 2 against, then 2 for | Lost on a tie, then passed six months later. | [query](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=North%20Johnson%20County%20MMD%201) |
| Prairie Ridge MMD 1B | Ellis | May 2, 2026 | $3.54B | none recorded | Still "Pending" seven months later. | [query](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Prairie%20Ridge%20MMD%201B) |
| Highland Lakes MUD 1 of Ellis County | Ellis | Nov 3, 2026 | $2.02B | 1 | First election, four weeks ago. | [query](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Highland%20Lakes%20MUD%201%20of%20Ellis%20County) |
| Waterford MUD 1 of Burnet County | Burnet | May 2, 2026 | $1.44B | 1 | First election in a ranked county. | [query](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Waterford%20MUD%201%20of%20Burnet%20County) |
| Rolling V Ranch WCID 4 of Wise County | Wise | Nov 5, 2024 | $1.43B | 1 | First election in a ranked county. | [query](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Rolling%20V%20Ranch%20WCID%204%20of%20Wise%20County) |
| Wise County WSD | Wise | May 3, 2025 | $39.9M water system | 355 for, 104 against | A water supplier with real voters. Context for Wise County water demand. | [query](https://data.texas.gov/resource/kbmc-qmvg.json?governmentname=Wise%20County%20WSD) |

### False-positive patterns

- **Most raw-land districts are subdivisions.** Harris and Travis hold 56 of the 81 new districts. The pattern of one voter and a billion dollars is the normal way Texas finances a master-planned neighborhood.
- **Totals include refunding authority.** Sandow MUD 1C's $6.18B counts each purpose twice: once to build and once to refund. Compare new money only.
- **"Technology" is school equipment.** Every technology proposition in the set belonged to a school district.
- **"Economic development" can be a coliseum.** San Angelo's $41.7M economic development bonds were for its coliseum.
- **County text is joined three ways.** Hyphens (`Milam-Williamson`), commas (`Tarrant, Wise`) and an ampersand (`Comal, Bexar, Guadalupe, Hays & Kendall`). The note says to split on the hyphen. That alone dropped 9 watched-county rows. Split on hyphen, comma and ampersand.
- **Substring filters catch neighbors.** `%HILL%` matched Hemphill and `%HARRIS%` matched Harrison. Six such rows were dropped after splitting.
- **Some results look wrong.** Lakesong MMD 1B is "Defeated" with 0 for and 0 against.

### How early it might warn

- **Later than the district's creation.** A district is created by TCEQ order or by special law before its first election. The radar's TCEQ sources cover air, stormwater and water rights, not district creation. Neither the creation nor the order calling the election is in this dataset.
- **After election day.** The rows appear after the election, with results about three weeks later. The order calling an election comes at least 78 days before election day under Texas law, so a district's own agenda would show it earlier.
- **Compared with the radar's sources.** An agenda of a city that consents to a district would come first. ERCOT and PUC filings name load and lines, which this data never does. TCEQ air and stormwater filings come when construction is near. A bond election tends to fall between consent and construction. This experiment did not measure that against a known project.

### Recommendation

- **Build a small context reader, not a scored collector.** One delta query a week for new election rows, plus one metadata request to catch a column change. **2 requests a week, about 104 a year.**
- Store every watched-county row. Flag water district rows with a first election and 10 or fewer votes. Show them to reviewers beside other records in the same county. Do not raise a signal from this source alone.
- **Outstanding debt and fees:** read once a year after the board posts a new fiscal year. 2 requests a year.
- **Private activity bond workbook:** do not collect. Data centers are not an eligible category and nothing in the 2026 workbook touches the radar's question.

## Source 2: Comptroller active franchise taxpayers

### What was asked and when

- 10:56 a.m. Metadata for `9cir-efmm`. Rows last updated November 25, 2026.
- 11:00 a.m. Companies with a charter date on or after January 1, 2026 whose name contains any of: data center, datacenter, data centre, data ctr, digital, hyperscale, hyper scale, compute, computing, AI campus, AI factory, AI infra, AI data, GPU, HPC, powered land, powered shell, technology park, tech campus, technology campus, cloud campus, megasite, mega site, large load, Stargate, infrastructure TX, gigawatt. **1,436 rows.**
- 11:01 a.m. Companies chartered on or after January 1, 2025 whose name starts with any name in `config/entities.yaml` or `config/study_payers.yaml`. **227 rows.** The study's own payer labels live in the database, which this experiment did not touch, so only the YAML names were used.
- 11:03 a.m. A lookup of 35 owner names from the radar's saved copy of the Comptroller's registered data center list, to compare dates. **68 rows.**

### What came back

- **"Digital" swamps the keyword query.** 1,191 of the 1,436 rows matched only "digital." Nearly all are marketing, media and design firms.
- **128 rows hold a strong term,** counted by the first term found: data center 67, digital infrastructure 21, HPC 8, AI terms 8, technology park or campus 7, datacenter 5, Stargate 4, hyperscale 3, gigawatt 2, GPU 1, large load 1, powered land 1. Between 6 and 17 a month.
- **NAICS is filled in 169 of 1,436 rows.** It cannot be used to sort them.
- **Arrival lag.** The newest charter date in a file updated November 25 is November 19. November charters total 78, against 135 a month earlier in the year. New companies seem to arrive over several weeks.
- **Two rows have a charter date of January 1, 2027.** These may be filings with a delayed effective date. Not checked.
- **One exact name match** to the YAML lists: Oracle America Cloud Services LLC, registered in Texas on September 10, 2025. The other 226 entity rows were prefix noise or known operator series.

### What fell in watched counties

The mailing county is a lawyer's or head office's county. It is not the site. The name is the better tie.

- 10 strong rows name a watched town or county. 2 are false: Taylor Technology Campus and Parker County Data Center Watch (see below). 2 are doubtful: the Round Rock pair. The other 6 are the four Red Oak companies, the Hubbard company and Lubbock Digital Infrastructure.
- 1 strong row has a rural watched mailing county and a plausible site name: Three Forks Data Center, LLC in Weatherford.
- Most operator series mail to Austin, so Travis County shows up for every QTS and Vantage company no matter where the site is.

### Rows worth a person's look

Each link opens the row in the state's portal.

| Company | Charter or Texas registration | Mailing city | Why look | Row |
|---|---|---|---|---|
| DB Data Center Red Oak 9, 10, 11 and 12, LLC | Feb 25 to Mar 2, 2026 | Dallas | Red Oak is in Ellis County. The Comptroller's list already has "DFW 9" to "DFW 12," each owned by DB Data Center Red Oak, LLC, effective October 1, 2025, with Oracle America Cloud Services LLC as occupant. The four numbers match. Whether the new companies are those buildings was not checked. | [9](https://data.texas.gov/resource/9cir-efmm.json?taxpayer_number=32104723328) |
| Nexus Data Center Hubbard CFCO LLC | Apr 30, 2026 | Austin | Hubbard is in Hill County. The Nexus Hubbard group is already on the Comptroller's list. | [row](https://data.texas.gov/resource/9cir-efmm.json?taxpayer_number=32105736196) |
| Three Forks Data Center, LLC | Jun 16, 2026 | Weatherford | Parker County address. Not on the Comptroller's list in the radar's November 19 copy. No site found. | [row](https://data.texas.gov/resource/9cir-efmm.json?taxpayer_number=32106596581) |
| Lubbock Digital Infrastructure LLC | Nov 6, 2026 | Saint Charles, Missouri | Names a ranked county. Out-of-state address. Not on the Comptroller's list. | [row](https://data.texas.gov/resource/9cir-efmm.json?taxpayer_number=32108895825) |
| NRG Tolar Power LLC | Aug 6, 2025 | Dallas | Tolar is in Hood County. A power company, not a data center. Shows how a generator for a large load could surface. Whose company it is was not checked. | [row](https://data.texas.gov/resource/9cir-efmm.json?taxpayer_number=32101517160) |
| Round Rock Data Center I, LLC and Round Rock Data Center I Power, LLC | Jun 15, 2026 | Dallas | Round Rock lies mostly in Williamson County, outside the list, with a part in Travis. | [row](https://data.texas.gov/resource/9cir-efmm.json?taxpayer_number=32106594875) |
| US Digital Mining Group, LLC | Feb 22, 2026 | Weatherford | Parker County address. Crypto mining uses the same power and sites. | [row](https://data.texas.gov/resource/9cir-efmm.json?taxpayer_number=32104667327) |
| Comanche Peak Partners, LLC | Sep 2, 2025 | Granbury | Hood County address. Shares a name with the Somervell County nuclear plant and with Comanche Peak Power Company LLC in the payer list. A shared name is not the same company. | [row](https://data.texas.gov/resource/9cir-efmm.json?taxpayer_number=32101957119) |
| South Texas Large Load, LLC | Apr 29, 2026 | Dallas | Names the ERCOT term. No county. | [row](https://data.texas.gov/resource/9cir-efmm.json?taxpayer_number=32105777554) |

Known operator series that are new since 2025 and are not in watched counties by name: QTS Dallas I DC1 to DC8, QTS Turkey DC1 to DC8, QTS Midland DC1 and DC2, QTS Big Spring, Vantage Data Centers TX301 to TX310, TX41, TX-E and TX51, Hutto Data Center 4, LFC Colorado City Data Center, Floresville Technology Campus, Mills County Technology Park, Soluna HPC D3 STX Holdco and the Bluestem, Paloma and Weil Road technology park companies. They are useful to the radar's whole-state view and as names to match later records against.

### Lead time against the Comptroller's list

The radar's saved copy of the Comptroller's registered data center list (November 19, 2026) gives an effective date for each registration. For 29 owners on it, the charter or Texas registration date in the franchise file was compared with that effective date.

- **27 of 29 were in the franchise file first.** Median lead: **105 days.** 15 led by 90 days or more. 9 led by 30 days or less.
- **2 came later.** MDC Building 1, LLC registered in Texas in April 2026, four months after its listed effective date of December 2025. Nexus Data Centers Hubbard LLC came 58 days after its group's July 2025 date.
- **Only 4 of the 29 have "data center" in the name.** Hutto Data Center 4 (231 days ahead), Aligned Data Centers (Abernathy) Propco (358 days ahead, Abernathy lies partly in Lubbock County), DB Data Center Red Oak (576 days ahead) and Nexus Data Centers Hubbard (58 days behind). Three more carry "DC." The rest are names like Walnut Springs ProjectCo, Rowan Stampede, Montera Infrastructure II or GIGA AFM. Walnut Springs ProjectCo is a Bosque County site by its listed name and was in the franchise file only 4 days ahead.
- The effective date is not the date the Comptroller posted the row. If rows are posted later, the lead is longer. That was not measured.

### False-positive patterns

- **Service firms:** consulting, staffing, "hiring events," academies, commissioning, construction managers, hardware sellers. Also HPC Plumbing and HPC Ministries.
- **Advocacy and trade groups:** Parker County Data Center Watch (a nonprofit in Azle), Texas Data Center Association, AI Infrastructure Association, Data Center Awareness. These name the subject and are not projects.
- **Town names that are cities elsewhere or ordinary words:** Taylor Technology Campus likely means the city of Taylor in Williamson County, not Taylor County. Austin the city is not Austin County. Also Hill (Hill Country), Wise, Meridian, Paradise, Morgan, Live Oak, Mesquite, Manor and Lancaster.
- **Prefix matches to known names:** dozens of unrelated "Oracle," "Amazon," "NRG," "Valero," "Alphabet" and "CenterPoint" companies. The radar's whole-name rule handles this. Keep it.
- **Companies named for a person** with "digital" or "HPC" in the name. They were left out of this write-up under the privacy rule.
- **The county code is strict alphabetical, not derived from FIPS.** Code 158 held Palacios (Matagorda County) and code 161 held Woodway (McLennan County). The rule (FIPS + 1) / 2 gives 161 for Matagorda and is wrong for it. The two orders differ only for counties from McCulloch to Maverick, so the other 29 watched counties should be unaffected. Codes for 13 watched counties were checked against the cities under them. The record layout was still not read.
- **Foreign companies (type CI) appear to carry their Texas registration date as the charter date,** not their formation date. MDC Building 1 is the example.

### How early it might warn

- **Earlier than the Comptroller's list,** by a median of about three months, when the name gives the project away. Most names do not.
- **Compared with agendas, ERCOT, PUC and TCEQ:** not measured against a known project. A project company is often formed before land is bought or a load study is filed, so it can come first. But it carries no site. A reviewer still needs an agenda, an ERCOT filing or a TCEQ permit to place it.
- **Best use:** a name list. When an agenda, a permit or an abatement later names "Three Forks Data Center, LLC," the radar already knows when it was formed and where it mails.

### Recommendation

- **Build a weekly collector.** Two requests a week:
  1. Rows with a charter date in the last 30 days, filtered to strong terms. Drop "digital" by itself and "compute" by itself. Keep "digital infrastructure." Thirty days, not fourteen, because rows arrive late.
  2. Rows whose name starts with a known operator or payer name, using the radar's whole-name matching.
  About 104 requests a year, one second or more apart.
- Tie to a county only by a watched county or town name inside the company name. Use the mailing county as a weak hint for rural counties only. Correct the Matagorda code to 158.
- Hold back names that look like a person's, as the note says.
- Treat each row as a company record, never a site. Raise a signal only when a second source names the same company or the same place.
- Also use the file to look up charter dates for owners on the Comptroller's list. That costs one request per batch of names.

## What could not be verified

- Whether any of the bond districts above serves a data center.
- Whether the Milam County Data Center on the Comptroller's list lies inside a Sandow district.
- Whether the Red Oak 9 to 12 companies are the DFW 9 to 12 buildings or financing entities.
- Who is behind Three Forks Data Center, Lubbock Digital Infrastructure, NRG Tolar Power or Comanche Peak Partners.
- The franchise file's record layout and organization codes. CI as a foreign company is an inference from the rows.
- Why two charter dates read January 1, 2027.
- When the Comptroller posted each registration, as opposed to its effective date.
- The portal's terms of service, still unread, as the earlier note said.
- How either source behaves from GitHub's servers. All requests came from a desk.

## Every request made

All on December 1, 2026, with the radar's user agent. Times are UTC. Status, then bytes. No request was refused, challenged or rate limited.

| # | Time | Host | Request | Status | Bytes |
|---|---|---|---|---|---|
| 1 | 16:56:21 | data.texas.gov | `GET /api/views/kbmc-qmvg.json` | 200 | 27,398 |
| 2 | 16:56:27 | data.texas.gov | `GET /api/views/9cir-efmm.json` | 200 | 37,709 |
| 3 | 16:56:41 | data.texas.gov | `GET /resource/kbmc-qmvg.json`, `$where` election date on or after 2024-01-01 and county like any of the 30 names, `$limit=5000` | 200 | 206,451 |
| 4 | 16:57:41 | data.texas.gov | `GET /resource/kbmc-qmvg.json`, `$where` type not ISD, election date on or after 2023-01-01 and issuer, purpose or description like any of 10 terms | 200 | 2,944 |
| 5 | 16:58:02 | data.texas.gov | `GET /resource/kbmc-qmvg.json`, `$select` issuer, county, first election date, count, `$where` type WD and county like any of the 30 names, `$group` issuer and county | 200 | 40,450 |
| 6 | 16:58:12 | www.brb.texas.gov | `GET /robots.txt` | 200 | 184 |
| 7 | 16:58:22 | www.brb.texas.gov | `GET /sitemap.xml` | 200 | 1,462 |
| 8 | 16:58:33 | www.brb.texas.gov | `GET /page-sitemap.xml` | 200 | 13,688 |
| 9 | 16:58:43 | www.brb.texas.gov | `GET /2026-program-year/` | 200 | 146,233 |
| 10 | 16:58:54 | www.brb.texas.gov | `HEAD /wp-content/uploads/2026/12/2026PABSUMMARY12.01.2026.xlsx` (180,525 bytes reported) | 200 | headers only |
| 11 | 16:59:04 | www.brb.texas.gov | `GET` the same workbook | 200 | 180,525 |
| 12 | 16:59:26 | data.texas.gov | `GET /resource/3qmf-seku.json?$limit=1&$order=fiscalyear DESC` | 200 | 691 |
| 13 | 16:59:39 | data.texas.gov | `GET /resource/3qmf-seku.json`, fiscal year 2025, closing on or after 2024-09-01, county like any of the 30 names | 200 | 145,938 |
| 14 | 17:00:08 | data.texas.gov | `GET /resource/9cir-efmm.json`, charter on or after 2026-01-01 and name like any of 27 terms, `$limit=5000` | 200 | 660,070 |
| 15 | 17:01:17 | data.texas.gov | `GET /resource/9cir-efmm.json`, charter on or after 2025-01-01 and name starting with any of 57 entity or payer names | 200 | 80,144 |
| 16 | 17:02:57 | data.texas.gov | `GET /resource/9cir-efmm.json`, name starting with any of 35 owner names from the Comptroller's list | 200 | 18,810 |

Requests to the same host were at least 5 seconds apart, and at least 10 seconds apart on www.brb.texas.gov, as its robots file asks. The robots file of data.texas.gov was read for the source notes earlier the same day and was not read again. The robots file of www.brb.texas.gov was read again before the sitemap.
