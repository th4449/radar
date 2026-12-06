# Prince William County pending planning cases and data center campus list

- Source id: `va_pwc_applications`
- Layers: https://gisweb.pwcva.gov/arcgis/rest/services/CountyMapper/LandDevelopment/MapServer/11 (Data Center Campuses) and https://gisweb.pwcva.gov/arcgis/rest/services/Planning/Land_Development/MapServer/4 (Planning Pending Cases)
- Checked: December 2, 2026. Robots file and terms read again on December 5, 2026, unchanged.
- Result: **read weekly.** No robots file and no bar on programs. The County's GIS Data Portal terms ask the user to indemnify the County. The owner accepted them on December 4, 2026 and the source was switched on. Stored copies are restricted, because a case is often named for a property.
- Layer: signal (land-use application)

## What was verified

- **Robots rules.** `https://gisweb.pwcva.gov/robots.txt` answered 404 to the radar's reader. The host publishes none.
- **The service.** `CountyMapper/LandDevelopment/MapServer?f=json` gives its credit as "Prince William County, VA" and its abilities as Map, Query and Data. It lists Data Center Buildings (layer 10) and Data Center Campuses (layer 11).
- **The campus layer's own credit:** the Planning Office, Development Services, Economic Development and Tourism, the Geospatial Technology Services team and Real Estate Assessments. Fields include the zoning case number, case name, campus name, project status, zoning district and planned and remaining floor area.
- **The pending cases layer.** Fields include the case number, type, name, the date sent on for review, a link to the staff report and the magisterial district. It also holds the accounts of the staff who made and last edited a row. The radar never asks for those.
- **Terms, GIS Data Portal.** https://gisdata-pwcgov.opendata.arcgis.com/pages/terms-of-use, read with a web reading tool. Six points. The data is "for reference purposes only". The County "reserves the right to deny access to certain datasets". The data is provided "as is". And: "the User agrees to indemnify and hold harmless the County and its officers, agents and all employees and volunteers, from any and all claims, liability damages, injuries and suits arising from the use of the digital maps and data therein or thereon by the User". Nothing on programs, reuse or credit. Read again on December 5, 2026: the same six points. The indemnity clause goes further than the words quoted above. It covers claims from use of the data by the user, by its employees or assignees and by any third parties. The same point has the user release the County from claims over errors in the data.
- **Terms, County Mapper.** The map application's notice, seen in a search result's copy of the page and not opened: information "is believed to be accurate but accuracy is not guaranteed", with a liability disclaimer.
- **Whether the portal's terms reach the map service** was not settled. The portal and the service publish the same County data from different hosts. The radar treats the terms as applying.

## What the saved copies show

No query was made to this host for data on December 2, 2026. The test fixtures are cut from copies the data center map project saved by hand on November 2, 2026.

- Campus list: 78 rows naming 63 zoning cases. Every row has a case number, and some cases have more than one row. By status: 53 planned, 15 pending, 10 completed.
- Pending cases: 133 rows. **13 are on the campus list. Only 3 of the 13 say data center in their own name.** So the campus list is what ties a case to a data center, and the collector reads it first.

## What the first run showed, December 5, 2026

Two queries, eight seconds apart, into a local database. Both answered.

- Campus list: 80 rows naming 63 zoning cases. By status: 55 planned, 15 pending, 10 completed. Against the November copy one case is new and one is gone.
- Pending cases: 132. **13 are on the campus list, the same 13 as in November.** Two carry "Datacenters" or "Data Services" in their own name. No pending case is named for a data center without being on the list. Three pending cases have no date, none of them on the list.
- Processing made 13 `zoning_application` signals and 13 sites in Prince William County, all sent to the reviewers. 119 cases gave no reason and made nothing.
- **The dates are old.** The 13 run from April 20, 2022 to June 3, 2026. Seven were sent on in 2022 or 2023. The layer is named for pending cases and gives no decision, so a reviewer has to check where each case stands before anything is said about it.
- **Two names are a family's property:** REZ2022-00019 and REZ2023-00018. The name is the County's, and it is in the signal a reviewer reads. Public text should use the case number.
- Two cases the campus list marks pending have no row in the pending layer, REZ2025-00032 and REZ2026-00022. They make no signal.
- The staff report links point to another County host, eservice.pwcgov.org. The radar stores the link and never opens it. Its robots rules were not read.
- The local rows were removed after they were read.

## What it tells the radar

- **A pending rezoning, proffer amendment or special use permit that the County's own list ties to a data center campus,** with the date it was sent on for review and the staff report's address.
- **What it cannot say.** The campus list has no dates, so a campus with no pending case makes no signal. A case name is the County's and some are named for a property. No applicant is given.

## How the collector works

See `collectors/va/pwc_applications.py` and `pwc_applications_list` in `pipeline/signals.py`.

1. Once a week, two queries: the campus list, then the pending cases. Both are read whole on every run, with no "only if changed" request: the pending cases cannot be marked without the campus list in hand. A list that says what it said last time is not stored again. Fields named one by one. Since December 5, 2026 each pending case comes with the boundary the County draws for it, in longitude and latitude, thinned to about ten meters. The campus list is asked for no boundaries.
2. The campus list is stored as it came. The pending cases are stored as an extract that marks each case with the campus the County ties it to, with the address, size and hash of the County's answer.
3. Processing makes one `zoning_application` signal for each pending case on the campus list or named for a data center, dated by its transmittal, in Prince William County.
4. One point is kept from each boundary: the center of its largest part. The boundary itself is not stored. The point is stored with the signal as a `place` and puts the site on the map. It never groups records. A point outside the County's box is not kept.

## For the owner

- **The indemnity clause.** Reading the County's data under these terms may bind the organization to hold the County harmless. The owner accepted the terms on December 4, 2026. The clause also covers use by third parties, which the question put to the owner did not spell out. The radar publishes to the public, so that part matters. Switching the source off is one line in `config/sources.yaml`.
- The County's agenda archive and its legacy document host bar programs. They are not part of this source.

## Requests made, December 2, 2026

- gisweb.pwcva.gov: robots, the two layers' descriptions and the service description. Four requests with the radar's user agent, at least five seconds apart. No data query.

## Requests made, December 5, 2026

- gisweb.pwcva.gov: robots, which answered 404 as before. Then one run: robots, the campus list and the pending cases, with the radar's user agent, at least five seconds apart.
- The terms page, read with a web reading tool.
- Later that day, for boundaries: the two layers' descriptions, one query of the pending cases with boundaries, and two local runs of the campus list and the pending cases. Seven requests with the radar's user agent, at least five seconds apart, robots read before each batch. Both layers hold polygons. The pending cases answered 132 rows, each with a boundary, in 89,702 bytes.

## Stand-in shapes, checked December 5, 2026

Loudoun County's plans layer draws records it has not placed on one shared shape. See `va_loudoun_applications.md`. The same test runs on Prince William's pending cases: a point that rows under four or more different leading names share is set aside. None was found in the 132 rows. Each of the 13 Prince William markers falls inside the largest part of its own case's boundary. Some boundaries are large and in several parts. One case covers 877 acres in 7 parts, and its marker sits 2 km from the farthest part.
