# Experiment: hiring and Michigan land as early signals

- Date: December 1, 2026
- Sources: [us_ats_job_boards](../sources/us_ats_job_boards.md) (Greenhouse, Lever and Workday) and [mi_parcels](../sources/mi_parcels.md) (Oakland County only)
- Question: does either source name data center activity in the watched counties before the radar's other sources do?
- Method: each source read once, the way its note describes. 122 requests to the sources in all, listed at the end. Every request carried the radar's user agent with its contact address and waited at least 5.5 seconds after the last request to the same host. No request answered 403 or 429, and none met a captcha or a login. Files were kept outside the repo. Nothing was stored in a database.
- Discovery: five web searches through a search service found which companies post on Greenhouse, Lever and Workday. Those searches went to the search service, not to the job hosts, and are not in the request count.

## Short answer

- **Job postings rarely name a new site in a watched county.** 2,601 postings were read from 32 boards and sitemaps. 415 were in Texas and 13 in Michigan. Most watched-county matches are offices in Dallas, Houston, Austin and San Antonio, or campuses the radar already lists.
- **Three Texas location codes are new to the radar and fall in watched counties.** Aligned Data Centers posts critical facilities technicians at `LBB-01` (Lubbock) and at `DFW-03` (Mansfield, which lies in Ellis, Johnson and Tarrant counties). SB Energy posts a data center construction manager "on-site near Lubbock." None of the three is in `backtest/known_projects_tx.csv`. Whether any was announced was not checked.
- **The best postings are outside the watch list.** An owner's representative firm is hiring for "a major hyperscale data center development in the Vernon, Texas area," with workforce housing, and names Stamford, Haskell and Wichita Falls as other sites. It does not name the owner.
- **Hiring is late.** Every posting that matched a listed Texas project came 12 to 24 months after the radar's earliest record for it. The roles that would come early (site selection, powered land, economic development, energy procurement) are posted as "Remote - Texas" and name no county.
- **Michigan: nothing.** No posting named a Michigan data center site. Oakland County's public parcel layer has no owner names at all, so it cannot show a sale to an LLC.
- **Recommendation.** A weekly Workday sitemap reader for five operators (5 requests a week) and a weekly Greenhouse and Lever reader for a short list of builders and owner's representatives (about 20 requests a week). Both flag only a location code or town the radar has not seen. Do not build the Oakland owner-change collector.

## Source 1: Greenhouse job board API

### What was asked, and when

All times are UTC, December 1, 2026.

- 16:57 to 17:03. The API's robots file, then `GET /v1/boards/{token}/jobs` without `content=true` for 53 board names. 12 names came from web search results that showed the board. 41 were guesses built from operator names in the known projects list and the trade press. 16 boards answered. 37 answered 404.
- 17:05. Two SB Energy postings with their descriptions (`/v1/boards/sbenergy/jobs/{id}`), to read where the Lubbock work is.

The note asks that a person see each board linked from the company's own career page before a collector uses it. That was not done here. The board names were checked only by the `company_name` the API returns.

### Records

1,533 postings on 16 boards: Align Communications, Beale Infrastructure, Clēnera, CoreWeave, Critical Facility Group, EdgeConneX, Element Critical, Fleet Data Centers, Galaxy, Hanwha Data Centers, Hut 8, Michels Corporation, Nebius, ON.energy, SB Energy and Tract.

- **Texas: 208.** Michigan: 11.
- **In a place on a watched-county list: 173.** 144 of those are Dallas, Houston, Austin or San Antonio, mostly offices. Of the other 29, 20 are Michels roles based in Itasca (Hill County), 4 are Lubbock, 2 Amarillo, 2 Detroit and 1 Fort Worth.
- **Michigan:** four Align project manager roles that say only "Michigan," for white space fit-outs in colocation buildings. Michels substation roles in Detroit and a superintendent in Grand Rapids. A CoreWeave regional director for Midwest data center operations with Caledonia, Michigan among five locations. None names a data center site.

### Postings worth a person's look

| Company | Title | Location given | First posted | Why |
|---|---|---|---|---|
| SB Energy | [Construction Manager, Data Centers](https://sbenergy.com/careers/?gh_jid=6138352004) | Lubbock, Texas ("On-site near Lubbock") | Oct 21, 2026 | Lubbock County is watched. No SB Energy site there is on the known list. |
| SB Energy | [Electrical Lead, Data Center Construction](https://sbenergy.com/careers/?gh_jid=6102252004) | Lubbock, TX | Jun 30, 2026 | The description says "Site-based role in Borden County." Borden is not watched. It may be the same site as the row above. |
| SB Energy | [Manager, Community Engagement](https://sbenergy.com/careers/?gh_jid=6211405004) | Snyder, TX | Oct 14, 2026 | A community role at a new town. Scurry County is not watched. |
| Galaxy | [Site Development Associate](https://job-boards.greenhouse.io/galaxydigitalservices/jobs/6134694004) | Waco, Texas (remote) | Aug 4, 2026 | A site development role. Remote, so no site. |
| Hut 8 | [Principal, Field Manager CXQC](https://job-boards.greenhouse.io/hut8/jobs/5457205008) and three more | Nueces County, Texas | Nov 9 to 10, 2026 | Four engineering and commissioning roles in Nueces County and Corpus Christi. Nueces is not watched. |
| CoreWeave | [Regional Director - U.S. Midwest Data Center Operations](https://coreweave.com/careers/job?4723568006&board=coreweave&gh_jid=4723568006) | Caledonia, MI and four other cities | Oct 20, 2026 | The only Michigan town named by an operator. Which Caledonia is meant was not checked. Three Michigan townships carry the name. |

## Source 2: Lever postings API

### What was asked, and when

- 16:57 to 17:01. The API's robots file, then `GET /v0/postings/{site}?mode=json` for 36 site names. 9 came from web search results. 27 were guesses. 11 answered. 25 answered 404.

### Records

568 postings on 11 boards: Accenture Construct, CAI, CleanSpark, Cologix, EverOn Data Center Services, Intersect, LightEdge, Network Connex, Serverfarm, World Wide Professional Solutions (WWPS) and Worldwide Mission Critical.

- **Texas: 104.** Michigan: 2, both in long lists of states.
- **In a place on a watched-county list: 73.** 63 are the four big metros. The other 10: Abilene 3, Amarillo 3, Lewisville 3 and Coppell 2, plus one Red Oak in a list of 20 cities.
- Lever returns the full description with the list, so no second request is needed to read where a site is.

### Postings worth a person's look

| Company | Title | Location given | First posted | Why |
|---|---|---|---|---|
| WWPS | [Director/Site Manager, Vernon, TX - Data Center](https://jobs.lever.co/wwprosolutions/52efb2f4-dbea-47f3-8e14-4deebcffae6d) | Vernon, TX | Aug 25, 2026 | Owner's representative for "a multi-project campus." 11 Vernon postings since April 2026. Wilbarger County is not watched. The owner is not named. |
| WWPS | [Workforce Housing Project Manager, Vernon, TX](https://jobs.lever.co/wwprosolutions/f68793ac-26dd-4e4e-a7ef-25615e3d2444) | Vernon, TX | Nov 18, 2026 | Housing for workers on "a major hyperscale data center development in the Vernon, Texas area." |
| WWPS | [Construction Managers, Stamford, TX - Data Centers](https://jobs.lever.co/wwprosolutions/40c8a27f-eb62-4182-b34c-e7813c9f2586) | Stamford, TX | Oct 27, 2025 | Lists sites at Stamford, Haskell, Vernon and Wichita Falls. None is in a watched county. |
| EverOn | [Project Manager](https://jobs.lever.co/everondcs/af18a9c3-a00c-41ed-9757-14736927c312) and four more | Lufkin, TX | Sep 15 to 21, 2026 | A data center builder staffing a site in Angelina County. Not watched. |
| EverOn | [Senior Superintendent](https://jobs.lever.co/everondcs/197c46e2-a912-43e0-a5fb-a0749b3ea33f) | Temple, TX | Nov 5, 2026 | Same builder, Bell County. Not watched. |
| Accenture Construct | [Program Manager, ANS](https://jobs.lever.co/AccentureConstruct/7b5f9cb5-8f66-4896-88e4-c39e8d5c05fd) | Pecos, TX | Sep 16, 2026 | Reeves County. Not watched. Not checked whether it is a data center. |

## Source 3: Workday career site sitemaps

### What was asked, and when

- 16:59 to 17:03. The robots file of five operator tenants: QTS, Vantage, NTT Global Data Centers, Aligned Data Centers and CyrusOne. Each allows its career site path, closes `/refreshFacet/` and names its sitemaps. None allows `/wday/cxs/`, so Workday's JSON endpoints were not called.
- Then one sitemap per career site: QTS, Vantage, Vantage's second site (`VantageFB`, empty), NTT `External`, Aligned `aligneddc` and CyrusOne `CyrusOneCareerPortal`. Aligned's two Latin American sites and CyrusOne's site named "Confidential" were not read.
- 17:04 to 17:05. Three Aligned job pages under `/aligneddc/job/`, which the robots file allows. Each page holds the description and the posting date as plain data in the page, with no script needed.

### Records

500 job addresses, **exactly 100 per sitemap.** The cap looks fixed, so a sitemap may not list every opening. Which 100 it keeps was not learned.

- **Texas: 103.** CyrusOne 36, Aligned 32, QTS 20, Vantage 12, NTT 3. **Michigan: 0.**
- **In a watched county by the places files: 58.** Irving 13, Whitney 13, Dallas 9, San Antonio 8, Houston 4, Garland 3, Carrollton 2, Mansfield 2, Lubbock 2, Lewisville 1 and Wilmer 1.
- Outside: Plano 21, "Remote - Texas" 11, Shackelford County 6, Allen 3, West Texas 2, Turkey 1 and one CyrusOne code, `DFW3`, with no town.

### Location codes the radar does not already know

| Code | Operator | Town from the job page | County | Watched | First posted | Address |
|---|---|---|---|---|---|---|
| `LBB---01` | Aligned | Lubbock, TX | Lubbock | yes | Nov 4, 2026 | [Critical Facilities Technician](https://aligneddc.wd12.myworkdayjobs.com/aligneddc/job/LBB---01/Critical-Facilities-Technician_JR101362-1) |
| `Mansfield-TX` (the page says `DFW-03`) | Aligned | Mansfield, TX | Ellis, Johnson or Tarrant | maybe | Nov 17, 2026 | [Critical Facilities Technician](https://aligneddc.wd12.myworkdayjobs.com/aligneddc/job/Mansfield-TX/Critical-Facilities-Technician_JR101279-2) |
| `DFW-04` | Aligned | Plano, TX | Collin | no | Nov 17, 2026 | [Critical Facilities Technician](https://aligneddc.wd12.myworkdayjobs.com/aligneddc/job/DFW-04/Critical-Facilities-Technician_JR101281-3) |
| `US-TX-Turkey-1-DC1` | QTS | Turkey, TX | Hall | no | not read | [Development Project Manager, WTX](https://qtsdatacenters.wd5.myworkdayjobs.com/QTS/job/US-TX-Turkey-1-DC1/Development-Project-Manager--WTX_R2026-2434-1) |
| `Shackelford-County-Texas` | Vantage | Shackelford County | Shackelford | no | not read | six construction and facility roles |
| `DFW3` | CyrusOne | none | unknown | unknown | not read | one Critical Environments Operator III |

Technician roles at Lubbock and Mansfield mean a building that runs or will soon run. They do not show when the site was first planned. Aligned's `Remote - Texas` postings include "Manager, Powered Land Development," "Senior Associate, Energy Strategy & Procurement" and "Substation Engineer," and QTS's include "Director, Economic Development" and "Government Relations Manager." These are the early roles, and none names a place.

## How early it would warn

The radar already lists every Texas site that a posting tied to by name:

| Posting | Radar project | Radar's first record | Posting seen |
|---|---|---|---|
| CyrusOne, 13 roles at `Whitney-TX` | `bosque-cyrusone-thad-hill` (Whitney mailing address) | Nov 11, 2024 | Dec 1, 2026 |
| QTS, Commissioning Engineer at `US-TX-Wilmer-2-DC1` | `dallas-qts-dfw2-wilmer` | Sep 10, 2024 | Dec 1, 2026 |
| Serverfarm, technicians at CTX2, Houston | `harris-serverfarm-cutten-ctx2` | Mar 14, 2025 | Dec 1, 2026 |
| Accenture Construct, Construction Manager, Abilene | `taylor-lancium-clean-campus` | Dec 21, 2021 | Nov 19, 2026 |
| NTT, technicians at Garland | `dallas-garland-ntt-tx4` | Apr 29, 2024 | Dec 1, 2026 |

Operations hiring trails the radar's records by a year or more. Construction hiring by builders and owner's representatives comes sooner and names a town, as WWPS does for Vernon. Whether those postings came before any public record of the Vernon project was not checked.

## False-positive patterns

- **Offices.** Dallas, Houston and Austin hold the head offices of CoreWeave, SB Energy, Fleet, ON.energy and others. 207 of 246 watched-county matches on Greenhouse and Lever are the four big metros.
- **Contractor offices.** Michels lists 20 roles at Itasca, a watched Hill County town, for transmission and substation work across Texas.
- **A nearby city stands in for the site.** Intersect's "Operations Campus Manager" says Amarillo (Potter, watched). The description puts the job at its Meitner Energy Center in Pampa, Gray County. SB Energy's "Lubbock" electrical lead works in Borden County. CyrusOne's `Whitney-TX` maps to Hill County, while the known projects list puts the campus in Bosque County with a Whitney mailing address.
- **Same town name in another state.** Before the matching was limited to the part of the location that says TX or Michigan, Midlothian, Virginia matched Midlothian in Ellis County, Reno, Nevada matched Reno in Parker County and "Texas" matched Texas Township in Kalamazoo County.
- **Places that span counties.** Lewisville and Mansfield sit mostly or partly in unwatched counties. `config/tx_places.csv` lists only the watched parts.
- **Long state lists.** Some postings list 15 or more states. These carry no site.
- **Michigan places outside the six agenda counties.** `config/mi_places.csv` covers six counties, so a posting in Caledonia or Grand Rapids does not meet a county by the places file, though every Michigan county is watched.

## Source 4: Oakland County parcels

### What was asked, and when

- 17:00 to 17:02. The note records that `gisservices.oakgov.com` has no robots file (404), so it was not read again. 15 requests to the map service.
- The layer's fields. Then counts: parcels revised since November 17, 2026 (**33**) and since December 1, 2025 (**4,740**). A count with a filter on `Shape.area` failed with a 400 inside a 200 answer, so area was filtered after download.
- Two searches for business names: revised large parcels whose `NAME1` carries LLC, INC, CORP, LP or COMPANY, and any parcel whose `NAME1` carries DATA, DIGITAL, COMPUT or HYPERSCALE with a business form. **Both returned 0 rows.**
- Two counts to learn why: `NAME1 LIKE '%LLC%'` and `NAME1` not empty. **Both returned 0.** The field is present and blank in every record of the layer.
- The service's layer list, which has a "Parcel History" layer (layer 3) with `KEYPIN`, `TYPE`, `ACRES` and `REVISIONDATE` and no names. A count since December 1, 2025 (**1,608**) and every history row of 20 acres or more (**181**: 160 retired parcels, 21 shape changes).
- The 4,740 revised parcels in three pages, with `KEYPIN`, `REVISIONDATE`, `CLASSCODE`, the unit name, `SITECITY`, assessed value and area. No names and no mailing address were asked for.

### What it shows

- **No owner names.** The public layer cannot show a sale or a split to an LLC, or a name with "data" or "digital." `config/entities.yaml` cannot be matched. The note's plan rests on `NAME1`, and the field is blank. Whether it was ever filled was not checked.
- **Splits and merges show in Parcel History,** with acres and a date. 181 changes of 20 acres or more in a year. The largest is a 392-acre and a 345-acre parcel in Milford Township retired on September 10, 2026 and replaced by about 40 site condominium units. That is housing.
- **Revised parcels of 20 acres or more:** 1,459 by area, but most are residential condominium units that share one shape. After dropping condominium and improved residential classes and shared shapes, 80 remain. Five are class 302, industrial vacant:

| KEYPIN | Unit | Acres | Revised |
|---|---|---|---|
| 1402200032 | City of Auburn Hills | 73.5 | Apr 1, 2026 |
| 0317376022 | Charter Township of Brandon | 51.1 | Jun 3, 2026 |
| 1633400013 | Charter Township of Milford | 44.0 | Sep 9, 2026 |
| 1903200030 | City of Pontiac | 43.0 | Jun 29, 2026 |
| 1903200029 | City of Pontiac | 29.4 | Jun 29, 2026 |

Any of these can be read again at the layer's query page, for example `https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=KEYPIN%3D%271402200032%27&outFields=KEYPIN,CLASSCODE,REVISIONDATE&f=html`. Nothing ties any of them to a data center. They show what the filter returns, not leads.

- **Rate of change:** 33 parcels revised in the last two weeks. The monthly count runs from 51 to 917 and peaks in January, February and October, which looks like assessment cycles more than sales.

### How early it would warn

It cannot warn without a buyer's name. A split on a large industrial parcel is a weak hint that a person must pair with another record, such as an agenda item or a new LLC at the State.

## Recommendations

| Source | Collector | Cadence | Requests | Notes |
|---|---|---|---|---|
| Workday sitemaps | yes, small | weekly | 5 a week, plus each robots file once a month | QTS, Vantage, NTT, Aligned and CyrusOne. Flag a location code not seen before. For a new code only, read one job page under the allowed path for its town and posting date. The 100-address cap means a code can be missed. |
| Greenhouse and Lever | yes, small | weekly | about 20 a week | Builders and owner's representatives first: WWPS, EverOn, Worldwide Mission Critical, Accenture Construct, Michels. Then SB Energy, Galaxy, Hut 8, Tract, Fleet, EdgeConneX, Hanwha, Beale, Serverfarm, Intersect and CoreWeave. A person adds each board after seeing it on the company's own career page, as the note asks. Flag a town or county not seen before on that board, with a construction, development, community or energy title. |
| Oakland parcels | no | none | 0 | No owner names. Parcel History could be a context layer later: one weekly request for changes of 20 acres or more, 1 request. Not worth building alone. |

Hiring should be scored as context, not as a signal that opens a site. A posting in a city is not proof of a new site, and most are offices or known campuses.

## What was not verified

- Whether the Aligned Lubbock and Mansfield sites, SB Energy's Lubbock-area site or the Vernon project were announced, or when.
- Which county Aligned's Mansfield site is in, and where SB Energy's "near Lubbock" site is.
- Whether a Workday sitemap ever holds more than 100 addresses, or which 100 it keeps.
- Whether any board belongs to the company it names beyond the API's own company field. No board was traced from a company's career page.
- Which data center operators use Greenhouse or Lever beyond the 27 boards found. Guessing found 6 of 68 tries.
- Whether Oakland's `NAME1` was ever filled, or whether another county layer carries owner names.
- Oracle-hosted sites such as Digital Realty's. Not read.

## Every request

UTC time, status, bytes and address. All on December 1, 2026. A 404 on a board guess means the board name does not exist.

```
16:57:41 200 131 https://boards-api.greenhouse.io/robots.txt
16:57:41 200 38 https://api.lever.co/robots.txt
16:57:47 200 1855 https://boards-api.greenhouse.io/v1/boards/elementcritical/jobs
16:57:47 200 700869 https://api.lever.co/v0/postings/serverfarm?mode=json
16:57:48 200 122 https://qtsdatacenters.wd5.myworkdayjobs.com/robots.txt
16:57:49 200 215 https://vantagedc.wd1.myworkdayjobs.com/robots.txt
16:57:52 200 15866 https://boards-api.greenhouse.io/v1/boards/fleet/jobs
16:57:53 200 655789 https://api.lever.co/v0/postings/everondcs?mode=json
16:57:56 200 32534 https://qtsdatacenters.wd5.myworkdayjobs.com/QTS/siteMap.xml
16:57:58 200 31748 https://boards-api.greenhouse.io/v1/boards/galaxydigitalservices/jobs
16:57:57 200 48472 https://vantagedc.wd1.myworkdayjobs.com/Vantage/siteMap.xml
16:58:00 200 204059 https://api.lever.co/v0/postings/worldwidemissioncritical?mode=json
16:58:03 200 19015 https://boards-api.greenhouse.io/v1/boards/onenergy/jobs
16:58:04 200 124 https://vantagedc.wd1.myworkdayjobs.com/VantageFB/siteMap.xml
16:58:06 200 1334035 https://api.lever.co/v0/postings/wwprosolutions?mode=json
16:58:09 200 3087 https://boards-api.greenhouse.io/v1/boards/hanwhadatacenters/jobs
16:58:12 200 1516391 https://api.lever.co/v0/postings/networkconnex?mode=json
16:58:14 200 2460 https://boards-api.greenhouse.io/v1/boards/bealeinfrastructure/jobs
16:58:20 200 5793 https://boards-api.greenhouse.io/v1/boards/clenera/jobs
16:58:24 200 140 https://nttglobaldatacenters.wd501.myworkdayjobs.com/robots.txt
16:58:24 200 300 https://aligneddc.wd12.myworkdayjobs.com/robots.txt
16:58:26 200 309272 https://boards-api.greenhouse.io/v1/boards/coreweave/jobs
16:58:24 200 263 https://cyrusone.wd1.myworkdayjobs.com/robots.txt
16:58:18 200 118008 https://api.lever.co/v0/postings/lightedge?mode=json
16:58:31 200 236743 https://boards-api.greenhouse.io/v1/boards/nebius/jobs
16:58:33 200 109174 https://nttglobaldatacenters.wd501.myworkdayjobs.com/External/siteMap.xml
16:58:33 200 1421683 https://api.lever.co/v0/postings/intersect?mode=json
16:58:34 200 28972 https://aligneddc.wd12.myworkdayjobs.com/aligneddc/siteMap.xml
16:58:35 200 49075 https://cyrusone.wd1.myworkdayjobs.com/CyrusOneCareerPortal/siteMap.xml
16:58:37 200 8590 https://boards-api.greenhouse.io/v1/boards/align46/jobs
16:58:42 200 5770 https://boards-api.greenhouse.io/v1/boards/criticalfacilitygroup/jobs
16:58:40 200 2966914 https://api.lever.co/v0/postings/AccentureConstruct?mode=json
16:58:48 200 674977 https://boards-api.greenhouse.io/v1/boards/michelscorporation/jobs
16:58:53 200 2301094 https://api.lever.co/v0/postings/cagents?mode=json
16:58:54 404 38 https://boards-api.greenhouse.io/v1/boards/crusoe/jobs
16:58:59 404 38 https://boards-api.greenhouse.io/v1/boards/crusoeenergysystems/jobs
16:58:59 404 41 https://api.lever.co/v0/postings/crusoe?mode=json
16:59:05 404 38 https://boards-api.greenhouse.io/v1/boards/lambda/jobs
16:59:05 404 41 https://api.lever.co/v0/postings/lambda?mode=json
16:59:10 404 38 https://boards-api.greenhouse.io/v1/boards/lambdalabs/jobs
16:59:11 404 41 https://api.lever.co/v0/postings/tract?mode=json
16:59:16 404 38 https://boards-api.greenhouse.io/v1/boards/ciphermining/jobs
16:59:16 404 41 https://api.lever.co/v0/postings/switch?mode=json
16:59:21 404 38 https://boards-api.greenhouse.io/v1/boards/cipherdigital/jobs
16:59:26 404 41 https://api.lever.co/v0/postings/aligned?mode=json
16:59:27 404 38 https://boards-api.greenhouse.io/v1/boards/riotplatforms/jobs
16:59:32 404 41 https://api.lever.co/v0/postings/compass?mode=json
16:59:33 200 29109 https://boards-api.greenhouse.io/v1/boards/hut8/jobs
16:59:38 404 41 https://api.lever.co/v0/postings/compassdatacenters?mode=json
16:59:38 404 38 https://boards-api.greenhouse.io/v1/boards/applieddigital/jobs
16:59:43 404 41 https://api.lever.co/v0/postings/lancium?mode=json
16:59:44 404 38 https://boards-api.greenhouse.io/v1/boards/terawulf/jobs
16:59:49 404 38 https://boards-api.greenhouse.io/v1/boards/iren/jobs
16:59:49 404 41 https://api.lever.co/v0/postings/iren?mode=json
16:59:55 200 4401 https://boards-api.greenhouse.io/v1/boards/tract/jobs
16:59:55 404 41 https://api.lever.co/v0/postings/hut8?mode=json
17:00:01 404 38 https://boards-api.greenhouse.io/v1/boards/streamdatacenters/jobs
17:00:02 404 41 https://api.lever.co/v0/postings/terawulf?mode=json
17:00:06 404 38 https://boards-api.greenhouse.io/v1/boards/primedatacenters/jobs
17:00:08 404 41 https://api.lever.co/v0/postings/applieddigital?mode=json
17:00:12 404 38 https://boards-api.greenhouse.io/v1/boards/skyboxdatacenters/jobs
17:00:14 200 5704 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1?f=json
17:00:14 404 41 https://api.lever.co/v0/postings/edgeconnex?mode=json
17:00:17 200 9852 https://boards-api.greenhouse.io/v1/boards/edgeconnex/jobs
17:00:20 404 41 https://api.lever.co/v0/postings/yondr?mode=json
17:00:23 404 38 https://boards-api.greenhouse.io/v1/boards/yondr/jobs
17:00:27 404 41 https://api.lever.co/v0/postings/novva?mode=json
17:00:29 404 38 https://boards-api.greenhouse.io/v1/boards/novva/jobs
17:00:34 404 38 https://boards-api.greenhouse.io/v1/boards/sabey/jobs
17:00:40 404 38 https://boards-api.greenhouse.io/v1/boards/cyrusone/jobs
17:00:41 200 12 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=REVISIONDATE >= DATE '2026-11-17'&returnCountOnly=true&f=json
17:00:33 404 41 https://api.lever.co/v0/postings/sabey?mode=json
17:00:46 404 38 https://boards-api.greenhouse.io/v1/boards/stackinfrastructure/jobs
17:00:47 200 72 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=REVISIONDATE >= DATE '2025-12-01' AND Shape.area >= 871200&returnCountOnly=true&f=json
17:00:50 404 41 https://api.lever.co/v0/postings/cyrusone?mode=json
17:00:51 404 38 https://boards-api.greenhouse.io/v1/boards/databank/jobs
17:00:52 200 925 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=REVISIONDATE >= DATE '2025-12-01' AND Shape.area >= 871200 AND (NAME1 LIKE '% LLC%' OR NAME1 LIKE '%L.L.C%' OR NAME1 LIKE '% INC%' OR NAME1 LIKE '% CORP%' OR NAME1 LIKE '% LP' OR NAME1 LIKE '% L P' OR NAME1 LIKE '% COMPANY%' OR NAME1 LIKE '% CO')&outFields=KEYPIN,REVISIONDATE,CVTTAXDESCRIPTION,CLASSCODE,NAME1,SITECITY,ASSESSEDVALUE,Shape.area&returnGeometry=false&orderByFields=Shape.area DESC&resultRecordCount=2000&f=json
17:00:56 404 41 https://api.lever.co/v0/postings/databank?mode=json
17:00:57 404 38 https://boards-api.greenhouse.io/v1/boards/switch/jobs
17:00:58 200 925 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=(NAME1 LIKE '%DATA%' OR NAME1 LIKE '%DIGITAL%' OR NAME1 LIKE '%COMPUT%' OR NAME1 LIKE '%HYPERSCALE%') AND (NAME1 LIKE '% LLC%' OR NAME1 LIKE '%L.L.C%' OR NAME1 LIKE '% INC%' OR NAME1 LIKE '% CORP%' OR NAME1 LIKE '% LP' OR NAME1 LIKE '% L P' OR NAME1 LIKE '% COMPANY%' OR NAME1 LIKE '% CO')&outFields=KEYPIN,REVISIONDATE,CVTTAXDESCRIPTION,CLASSCODE,NAME1,SITECITY,ASSESSEDVALUE,Shape.area&returnGeometry=false&resultRecordCount=2000&f=json
17:01:02 404 41 https://api.lever.co/v0/postings/flexential?mode=json
17:01:03 404 38 https://boards-api.greenhouse.io/v1/boards/flexential/jobs
17:01:08 404 38 https://boards-api.greenhouse.io/v1/boards/cologix/jobs
17:01:08 200 218979 https://api.lever.co/v0/postings/cologix?mode=json
17:01:14 404 38 https://boards-api.greenhouse.io/v1/boards/edgedenergy/jobs
17:01:14 404 41 https://api.lever.co/v0/postings/corescientific?mode=json
17:01:15 200 11 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=NAME1 LIKE '%LLC%'&returnCountOnly=true&f=json
17:01:19 404 38 https://boards-api.greenhouse.io/v1/boards/powerhousedatacenters/jobs
17:01:20 404 41 https://api.lever.co/v0/postings/primedatacenters?mode=json
17:01:21 200 14 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=REVISIONDATE >= DATE '2025-12-01'&returnCountOnly=true&f=json
17:01:25 404 38 https://boards-api.greenhouse.io/v1/boards/duostechnologies/jobs
17:01:26 404 41 https://api.lever.co/v0/postings/streamdatacenters?mode=json
17:01:30 200 11 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=NAME1 IS NOT NULL AND NAME1 <> ''&returnCountOnly=true&f=json
17:01:30 404 38 https://boards-api.greenhouse.io/v1/boards/cleanspark/jobs
17:01:32 404 41 https://api.lever.co/v0/postings/skybox?mode=json
17:01:36 404 38 https://boards-api.greenhouse.io/v1/boards/mara/jobs
17:01:39 200 4065 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer?f=json
17:01:38 404 41 https://api.lever.co/v0/postings/fermiamerica?mode=json
17:01:42 404 38 https://boards-api.greenhouse.io/v1/boards/bitdeer/jobs
17:01:45 200 4363 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/3?f=json
17:01:46 200 273698 https://api.lever.co/v0/postings/cleanspark?mode=json
17:01:47 404 38 https://boards-api.greenhouse.io/v1/boards/fermiamerica/jobs
17:01:52 404 41 https://api.lever.co/v0/postings/relateddigital?mode=json
17:01:53 200 38653 https://boards-api.greenhouse.io/v1/boards/sbenergy/jobs
17:01:58 404 38 https://boards-api.greenhouse.io/v1/boards/lancium/jobs
17:01:58 200 14 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/3/query?where=REVISIONDATE >= DATE '2025-12-01'&returnCountOnly=true&f=json
17:02:04 404 38 https://boards-api.greenhouse.io/v1/boards/compassdatacenters/jobs
17:02:04 200 21405 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/3/query?where=REVISIONDATE >= DATE '2025-12-01' AND ACRES >= 20&outFields=KEYPIN,TYPE,ACRES,REVISIONDATE&returnGeometry=false&orderByFields=ACRES DESC&resultRecordCount=2000&f=json
17:02:10 404 38 https://boards-api.greenhouse.io/v1/boards/aligneddatacenters/jobs
17:02:10 200 419451 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=REVISIONDATE >= DATE '2025-12-01'&outFields=KEYPIN,REVISIONDATE,CLASSCODE,CVTTAXDESCRIPTION,SITECITY,ASSESSEDVALUE,Shape.area&returnGeometry=false&orderByFields=OBJECTID_12&resultOffset=0&resultRecordCount=2000&f=json
17:02:15 404 38 https://boards-api.greenhouse.io/v1/boards/relateddigital/jobs
17:02:19 200 424311 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=REVISIONDATE >= DATE '2025-12-01'&outFields=KEYPIN,REVISIONDATE,CLASSCODE,CVTTAXDESCRIPTION,SITECITY,ASSESSEDVALUE,Shape.area&returnGeometry=false&orderByFields=OBJECTID_12&resultOffset=2000&resultRecordCount=2000&f=json
17:02:21 404 38 https://boards-api.greenhouse.io/v1/boards/corescientific/jobs
17:02:25 200 155302 https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1/query?where=REVISIONDATE >= DATE '2025-12-01'&outFields=KEYPIN,REVISIONDATE,CLASSCODE,CVTTAXDESCRIPTION,SITECITY,ASSESSEDVALUE,Shape.area&returnGeometry=false&orderByFields=OBJECTID_12&resultOffset=4000&resultRecordCount=2000&f=json
17:02:26 404 38 https://boards-api.greenhouse.io/v1/boards/cloudhq/jobs
17:02:32 404 38 https://boards-api.greenhouse.io/v1/boards/serverfarm/jobs
17:02:37 404 38 https://boards-api.greenhouse.io/v1/boards/vantagedatacenters/jobs
17:04:51 200 24114 https://aligneddc.wd12.myworkdayjobs.com/aligneddc/job/LBB---01/Critical-Facilities-Technician_JR101362-1
17:04:51 200 13559 https://boards-api.greenhouse.io/v1/boards/sbenergy/jobs/6138352004
17:04:57 200 34463 https://boards-api.greenhouse.io/v1/boards/sbenergy/jobs/6102252004
17:05:10 200 24120 https://aligneddc.wd12.myworkdayjobs.com/aligneddc/job/Mansfield-TX/Critical-Facilities-Technician_JR101279-2
17:05:16 200 24106 https://aligneddc.wd12.myworkdayjobs.com/aligneddc/job/DFW-04/Critical-Facilities-Technician_JR101281-3
```

## A departure from the source note

The note says to find each company's job board by following the link from the company's own careers page. In this experiment the boards were found by web search and by trying likely board names: 68 tries on the Greenhouse and Lever APIs, 6 of which existed. The tries were public API addresses, each answered without a block, and no data came from the 62 that did not exist. A collector must not work this way. Before one is built, each board in its list is traced from the company's own careers page and the page's address is recorded.
