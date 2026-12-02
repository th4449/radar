# Prince William County pending planning cases and data center campus list

- Source id: `va_pwc_applications`
- Layers: https://gisweb.pwcva.gov/arcgis/rest/services/CountyMapper/LandDevelopment/MapServer/11 (Data Center Campuses) and https://gisweb.pwcva.gov/arcgis/rest/services/Planning/Land_Development/MapServer/4 (Planning Pending Cases)
- Checked: December 2, 2026
- Result: **built and switched off, waiting on the owner.** No robots file and no bar on programs. But the County's GIS Data Portal terms ask the user to indemnify the County. Accepting that is the owner's call.
- Layer: signal (land-use application)

## What was verified

- **Robots rules.** `https://gisweb.pwcva.gov/robots.txt` answered 404 to the radar's reader. The host publishes none.
- **The service.** `CountyMapper/LandDevelopment/MapServer?f=json` gives its credit as "Prince William County, VA" and its abilities as Map, Query and Data. It lists Data Center Buildings (layer 10) and Data Center Campuses (layer 11).
- **The campus layer's own credit:** the Planning Office, Development Services, Economic Development and Tourism, the Geospatial Technology Services team and Real Estate Assessments. Fields include the zoning case number, case name, campus name, project status, zoning district and planned and remaining floor area.
- **The pending cases layer.** Fields include the case number, type, name, the date sent on for review, a link to the staff report and the magisterial district. It also holds the accounts of the staff who made and last edited a row. The radar never asks for those.
- **Terms, GIS Data Portal.** https://gisdata-pwcgov.opendata.arcgis.com/pages/terms-of-use, read with a web reading tool. Six points. The data is "for reference purposes only". The County "reserves the right to deny access to certain datasets". The data is provided "as is". And: "the User agrees to indemnify and hold harmless the County and its officers, agents and all employees and volunteers, from any and all claims, liability damages, injuries and suits arising from the use of the digital maps and data therein or thereon by the User". Nothing on programs, reuse or credit.
- **Terms, County Mapper.** The map application's notice, seen in a search result's copy of the page and not opened: information "is believed to be accurate but accuracy is not guaranteed", with a liability disclaimer.
- **Whether the portal's terms reach the map service** was not settled. The portal and the service publish the same County data from different hosts. The radar treats the terms as applying.

## What the saved copies show

No query was made to this host for data on December 2, 2026. The test fixtures are cut from copies the data center map project saved by hand on November 2, 2026.

- Campus list: 78 rows, 63 with a zoning case number. By status: 53 planned, 15 pending, 10 completed.
- Pending cases: 133 rows. **13 are on the campus list. Only 3 of the 13 say data center in their own name.** So the campus list is what ties a case to a data center, and the collector reads it first.

## What it tells the radar

- **A pending rezoning, proffer amendment or special use permit that the County's own list ties to a data center campus,** with the date it was sent on for review and the staff report's address.
- **What it cannot say.** The campus list has no dates, so a campus with no pending case makes no signal. A case name is the County's and some are named for a property. No applicant is given.

## How the collector works

See `collectors/va/pwc_applications.py` and `pwc_applications_list` in `pipeline/signals.py`.

1. Once a week, two queries: the campus list, then the pending cases. Fields named one by one, no shapes.
2. The campus list is stored as it came. The pending cases are stored as an extract that marks each case with the campus the County ties it to, with the address, size and hash of the County's answer.
3. Processing makes one `zoning_application` signal for each pending case on the campus list or named for a data center, dated by its transmittal, in Prince William County.

## For the owner

- **The indemnity clause.** Reading the County's data under these terms may bind the organization to hold the County harmless. Until the owner accepts that, no program asks this host for data.
- The County's agenda archive and its legacy document host bar programs. They are not part of this source.

## Requests made, December 2, 2026

- gisweb.pwcva.gov: robots, the two layers' descriptions and the service description. Four requests with the radar's user agent, at least five seconds apart. No data query.
